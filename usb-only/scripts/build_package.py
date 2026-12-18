"""Rebuild the changed files of C:/BrawlLab/usbonly/package from the clean P+ 3.2.1 Lite files."""
import shutil, sys
from pathlib import Path
sys.path.insert(0, 'C:/BrawlLab/usbonly/scripts')
from mk_usb_image import meta_usb, gct_with_usbfs
P = Path('C:/BrawlLab/usbonly/package-next'); L = Path('C:/BrawlLab/usbonly/lite'); A = P / 'apps/project+'
shutil.copy2('C:/BrawlLab/usbonly/out/loader_usb.dol', A / 'loader.dol')
shutil.copy2(L / 'apps/project+/boot.elf', A / 'boot.elf')        # HBC runs boot.elf first
shutil.copy2('C:/BrawlLab/usbonly/out/bml_boot.dol', A / 'boot.dol')  # same BML as a DOL
(A / 'meta.xml').write_bytes(meta_usb((L / 'apps/project+/meta.xml').read_bytes()))
code = Path('C:/BrawlLab/usbonly/usbdrv/usbfs_codes.bin').read_bytes()
(P / 'Project+/RSBE01.GCT').write_bytes(gct_with_usbfs((L / 'Project+/RSBE01.GCT').read_bytes(), code))
(P / 'Project+/pf/plugins/PPOnline.rel').write_bytes(Path('C:/BrawlLab/rel/player.rel').read_bytes())
print('package rebuilt')
