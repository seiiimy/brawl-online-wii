#!/bin/bash
cd "/c/Users/Chandler/NEW project/bo-check22/usb-only/scripts"
reset() { py -3.12 -I -c "
import sys,struct; sys.path.insert(0,'.'); import fat32
with open('C:/BrawlLab/start23/seimy.raw','r+b') as f:
    for s in (36224,36230): f.seek(s*512+28); f.write(struct.pack('<I',36224))
fs=fat32.open_image('C:/BrawlLab/start23/seimy.raw',writable=True)
fs.write_file('/Project+/RSBE01.GCT',open('C:/BrawlLab/start23/usb_gct_68803b76.GCT','rb').read()); fs.delete('/Project+/RSBE01.v30'); fs.flush()"; }
show() { L=/c/BrawlLab/usbonly/test/$1/user/Logs/dolphin.log; echo "== $1"; grep -E "USBFS|BO-Wii|common2|Exception|Starting IOS 00000001000000f" $L | cut -c40-170 | awk '!s[$0]++' | head -6; py -3.12 -I -c "
import sys; sys.path.insert(0,'.'); import fat32
fs=fat32.open_image('C:/BrawlLab/start23/seimy.raw')
try: print(fs.read_file('/apps/brawl-wii-check/start-test.txt').decode())
except Exception as e: print('no start-test')"; }
reset; cd /c/BrawlLab/start23; IMG=/c/BrawlLab/start23/seimy.raw NAND=/c/BrawlLab/usbonly/nand_modmii DOLSRC=C:/BrawlLab/start23/boot_v35.dol NOBUILD=1 SECS=200 bash streamrun.sh sv1 >/dev/null 2>&1; cd -  >/dev/null; show sv1
reset; cd /c/BrawlLab/start23; SDON=True SDWRITE=True SDRAW='C:\BrawlLab\start23\emptysd.raw' IMG=/c/BrawlLab/start23/seimy.raw NAND=/c/BrawlLab/usbonly/nand_modmii DOLSRC=C:/BrawlLab/start23/boot_v35.dol NOBUILD=1 SECS=200 bash streamrun.sh sv2 >/dev/null 2>&1; cd - >/dev/null; show sv2
echo SDM_DONE
