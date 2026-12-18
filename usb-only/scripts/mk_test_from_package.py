"""Test USB image = MBR + clean P+ 3.2.1 Lite volume, with every file of the package copied over.
  py -3.12 mk_test_from_package.py OUT_RAW [--debug] [--autoboot]"""
import os, struct, sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import fat32, patch_sd
out = Path(sys.argv[1]); flags = sys.argv[2:]
src = 'C:/BrawlLab/lite321.raw'; pkg = Path('C:/BrawlLab/usbonly/package')
with open(src, 'rb') as s, open(out, 'wb') as d:
    vol0 = bytearray(s.read(512)); size = os.path.getsize(src) // 512
    mbr = bytearray(512)
    mbr[0x1BE:0x1CE] = bytes([0, 0xFE, 0xFF, 0xFF, 0x0C, 0xFE, 0xFF, 0xFF]) + struct.pack('<II', 2048, size)
    mbr[0x1FE:0x200] = b'\x55\xaa'
    d.write(mbr + bytes(2047 * 512)); struct.pack_into('<I', vol0, 0x1C, 2048); d.write(vol0)
    while True:
        b = s.read(1 << 22)
        if not b: break
        d.write(b)
with open(out, 'rb') as f:
    fs = fat32.Fat32(f)
    adds = []
    for p in pkg.rglob('*'):
        if p.is_file() and p.name != 'INSTALL.txt':
            rel = '/' + p.relative_to(pkg).as_posix()
            data = p.read_bytes()
            try: old = fs.read_file(rel)
            except Exception: old = None
            if old != data: adds.append((data, rel))
    cfg = fs.read_file('/Project+/launcher/config.xml')
if '--debug' in flags: cfg = cfg.replace(b'<debugToFile>false</debugToFile>', b'<debugToFile>true</debugToFile>')
if '--autoboot' in flags: cfg = cfg.replace(b'<autoBoot>false</autoBoot>', b'<autoBoot>true</autoBoot>')
adds.append((cfg, '/Project+/launcher/config.xml'))
for l in patch_sd.patch_image(out, adds, removes=[]): print(l)
