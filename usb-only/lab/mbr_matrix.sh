#!/bin/bash
cd "/c/Users/Chandler/NEW project/bo-check22/usb-only/scripts"
prep() { py -3.12 -I -c "
import sys,struct; sys.path.insert(0,'.'); import fat32
with open('C:/BrawlLab/start23/seimy.raw','r+b') as f:
    f.seek(0); m=bytearray(f.read(512))
    m[0:3]=bytes.fromhex('$1'); f.seek(0); f.write(m)
fs=fat32.open_image('C:/BrawlLab/start23/seimy.raw',writable=True)
fs.write_file('/Project+/RSBE01.GCT',open('C:/BrawlLab/start23/usb_gct_68803b76.GCT','rb').read())
for n in ('/Project+/RSBE01.v30','/Project+/RSBE01.lab'): fs.delete(n)
fs.flush()"; }
show() { L=/c/BrawlLab/usbonly/test/$1/user/Logs/dolphin.log; echo "== $1 $2"; grep -E "USBFS|BO-Wii|common2|800264|Exception|DSI" $L | cut -c40-170 | awk '!s[$0]++' | head -6; }
run() { cd /c/BrawlLab/start23; IMG=/c/BrawlLab/start23/seimy.raw NAND=/c/BrawlLab/usbonly/nand_modmii DOLSRC=$2 NOBUILD=1 SECS=200 bash streamrun.sh $1 >/dev/null 2>&1; cd - >/dev/null; show $1 "$3"; }
prep eb5890; run mb1 C:/BrawlLab/start23/boot_v35.dol "v35, MBR starts EB 58 90"
prep eb5890; run mb2 C:/BrawlLab/start23/boot_v36.dol "v36, MBR starts EB 58 90"
prep 000000; run mb3 C:/BrawlLab/start23/boot_v36.dol "v36, plain MBR"
echo MBR_DONE
