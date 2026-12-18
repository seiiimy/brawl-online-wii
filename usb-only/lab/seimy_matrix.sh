#!/bin/bash
# Baseline (v34-era app + v31 GCT 68803b76) vs v36 (new driver GCT) on the Seimy-layout image.
cd "/c/Users/Chandler/NEW project/bo-check22/usb-only/scripts"
setgct() { py -3.12 -I -c "
import sys; sys.path.insert(0,'.'); import fat32
fs=fat32.open_image('C:/BrawlLab/start23/seimy.raw',writable=True)
fs.write_file('/Project+/RSBE01.GCT',open('$1','rb').read()); fs.delete('/Project+/RSBE01.v30'); fs.flush()"; }
sethidden() { py -3.12 -I -c "
import struct
with open('C:/BrawlLab/start23/seimy.raw','r+b') as f:
    for s in (36224,36230):
        f.seek(s*512+28); f.write(struct.pack('<I',$1))"; }
report() { L=/c/BrawlLab/usbonly/test/$1/user/Logs/dolphin.log; echo "== $1"; grep -E "USBFS|BO-Wii|common2|Exception|Invalid" $L | cut -c40-170 | awk '!s[$0]++' | head -6; }
run() { cd /c/BrawlLab/start23; IMG=/c/BrawlLab/start23/seimy.raw NAND=/c/BrawlLab/usbonly/nand_modmii DOLSRC=$2 NOBUILD=1 SECS=200 bash streamrun.sh $1 >/dev/null 2>&1; cd "/c/Users/Chandler/NEW project/bo-check22/usb-only/scripts"; report $1; }
GOLD=C:/BrawlLab/start23/usb_gct_68803b76.GCT
py -3.12 -I -c "
import sys; sys.path.insert(0,'.'); import fat32
open('$GOLD','wb').write(fat32.open_image('C:/BrawlLab/start23/usb.raw').read_file('/Project+/RSBE01.GCT'))"
sethidden 36224; setgct $GOLD; run sm1 C:/BrawlLab/start23/boot_test.dol
setgct $GOLD; run sm2 C:/BrawlLab/start23/boot_v36.dol
sethidden 0; setgct $GOLD; run sm3 C:/BrawlLab/start23/boot_test.dol
setgct $GOLD; run sm4 C:/BrawlLab/start23/boot_v36.dol
echo MATRIX_DONE
