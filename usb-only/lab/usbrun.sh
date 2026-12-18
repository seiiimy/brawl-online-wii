#!/bin/bash
# usbrun.sh NAME [extra CHECK_BUILD flags]: lab build, put it on the USB-only test image, run Dolphin (no SD, disc in).
set -e
N=$1; X=${2:-}
wsl -e bash -lc "cd '/mnt/c/Users/Chandler/NEW project/bo-check22' && export CHECK_BUILD='32 -DSTART_TEST=1 $X' DEVKITPRO=~/bosdk BO_SOURCE=~/bosdk BEARSSL_SRC=~/bosdk/libs/bearssl BEARSSL_WII=~/bosdk/build/wii/libbearssl.a && bash console/build.sh 2>&1 | grep -E 'error|boot.dol'" 2>&1 | grep -v GnuPG
cd "/c/Users/Chandler/NEW project/bo-check22/usb-only/scripts"
py -3.12 -I -c "
import sys; sys.path.insert(0,'.'); import fat32
fs=fat32.open_image('C:/BrawlLab/start23/usb.raw',writable=True)
fs.write_file('/apps/brawl-wii-check/boot.dol',open(r'C:/Users/Chandler/NEW project/bo-check22/console/build/boot.dol','rb').read())
fs.delete('/apps/brawl-wii-check/start-test.txt'); fs.flush()"
cd /c/BrawlLab; SHOTEVERY=600 bash run_test_xfb.sh $N /c/BrawlLab/start23/usb.raw "/c/Users/Chandler/NEW project/bo-check22/console/build/boot.dol" ${SECS:-110} >/dev/null
grep -E "usb2: opened|USBFS|common2|BO-Wii|Exception" /c/BrawlLab/usbonly/test/$N/user/Logs/dolphin.log | cut -c55-170 | head -8
