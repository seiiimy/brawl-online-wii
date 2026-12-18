#!/bin/bash
# streamrun.sh NAME [extra CHECK_BUILD flags]: lab build onto usbstream.raw (Brawl as WBFS on the USB), no SD, NO disc, fake d2x IOS 249.
set -e
N=$1; X=${2:-}
if [ -z "${NOBUILD:-}" ]; then
wsl -e bash -lc "cd '/mnt/c/Users/Chandler/NEW project/bo-check22' && export CHECK_BUILD='32 -DSTART_TEST=1 $X' DEVKITPRO=~/bosdk BO_SOURCE=~/bosdk BEARSSL_SRC=~/bosdk/libs/bearssl BEARSSL_WII=~/bosdk/build/wii/libbearssl.a && bash console/build.sh 2>&1 | grep -E 'error|boot.dol'" 2>&1 | grep -v GnuPG
fi
cd "/c/Users/Chandler/NEW project/bo-check22/usb-only/scripts"
py -3.12 -I -c "
import sys; sys.path.insert(0,'.'); import fat32
fs=fat32.open_image('$(cygpath -m ${IMG:-/c/BrawlLab/start23/usbstream.raw})',writable=True)
fs.write_file('/apps/brawl-wii-check/boot.dol',open(r'${DOLSRC:-C:/Users/Chandler/NEW project/bo-check22/console/build/boot.dol}','rb').read())
fs.delete('/apps/brawl-wii-check/start-test.txt'); fs.flush()"
cd /c/BrawlLab; DISC= NANDEXTRA=${NAND:-/c/BrawlLab/usbonly/nand249} SHOTEVERY=600 bash run_test_xfb.sh $N ${IMG:-/c/BrawlLab/start23/usbstream.raw} "${DOLSRC:-/c/Users/Chandler/NEW project/bo-check22/console/build/boot.dol}" ${SECS:-150} >/dev/null
grep -E "SETFRAG|cIOS DI|usb2: opened|USBFS|common2|BO-Wii|Exception|IOS_ReloadIOS|Reload|249" /c/BrawlLab/usbonly/test/$N/user/Logs/dolphin.log | cut -c40-200 | head -30
