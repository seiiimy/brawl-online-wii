"""Build the USB-only candidate files and a test USB image (MBR, FAT32 partition at LBA 2048).

  py -3.12 mk_usb_image.py SRC_RAW OUT_RAW [--autoboot] [--plugin REL] [--no-usbfs]

SRC_RAW: the clean Project+ 3.2.1 Lite FAT32 image. OUT_RAW is created (never overwritten).
Changed files on the image:
  /apps/project+/meta.xml        codespath=usb:/project+
  /Project+/RSBE01.GCT           + Gecko C0 "USB drive instead of SD" (inserted after the header)
  /Project+/pf/plugins/PPOnline.rel  (optional)
  /Project+/launcher/config.xml  autoBoot true (only with --autoboot, for unattended tests)
"""
import argparse, os, shutil, struct, sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import fat32, patch_sd

GCT_HEADER = bytes.fromhex('00D0C0DE00D0C0DE')

def gct_with_usbfs(gct: bytes, code: bytes) -> bytes:
    """code = C0 installer + E0/F0 terminator + driver blobs. It replaces the GCT's final
    E0/F0 lines, so the P+ codes keep their addresses and only the tail grows (P+'s codelist sits
    in a memory hole that the game reuses past the original end)."""
    term = bytes.fromhex('E000000080008000F000000000000000')
    assert gct[:8] == GCT_HEADER and gct.endswith(term), 'not a P+ GCT'
    assert code not in gct, 'already patched'
    # P+'s SDHC fixes patch the original SD driver inside the area the USB driver now uses
    # (FilePatchCode.asm: op bl @ 803EEA20/803EEC1C/803EEB6C/803EED68, HOOK @ 803EEE18). They only
    # matter for the replaced SD driver: point the four writes at a scratch word (0x80002FF8) and
    # move the hook to unused space after the driver blob (0x803EE8D0, never executed).
    g = bytearray(gct)
    for off, old, new in [(0x6960, 'C23EEE18', 'C23EE8D0'),
                          (0x6A80, '043EEA20', '04002FF8'), (0x6A88, '043EEC1C', '04002FF8'),
                          (0x6AC0, '043EEB6C', '04002FF8'), (0x6AC8, '043EED68', '04002FF8')]:
        assert g[off:off + 4] == bytes.fromhex(old), hex(off)
        g[off:off + 4] = bytes.fromhex(new)
    gct = bytes(g)
    # keep an E0 (end all if-blocks) in front: the last P+ code is a conditional (MultiGCT)
    return gct[:-8] + code

def meta_usb(meta: bytes) -> bytes:
    old = b'<arg>codespath=sd:/project+</arg>'
    assert old in meta, 'unexpected meta.xml'
    return meta.replace(old, b'<arg>codespath=usb:/project+</arg>')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('--autoboot', action='store_true')
    ap.add_argument('--plugin', type=Path)
    ap.add_argument('--no-usbfs', action='store_true')
    ap.add_argument('--files-out', type=Path, help='also write the changed files here')
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit('output exists')
    code = (here.parent / 'usbdrv' / 'usbfs_codes.bin').read_bytes()
    # MBR + 1 MiB gap + the volume (hidden sectors = 2048)
    with open(a.src, 'rb') as s, open(a.out, 'wb') as d:
        vol0 = bytearray(s.read(512))
        assert vol0[0x52:0x5A] == b'FAT32   ', 'source must be a FAT32 volume image'
        size = os.path.getsize(a.src) // 512
        mbr = bytearray(512)
        mbr[0x1BE:0x1CE] = bytes([0x00, 0xFE, 0xFF, 0xFF, 0x0C, 0xFE, 0xFF, 0xFF]) + struct.pack('<II', 2048, size)
        mbr[0x1B8:0x1BC] = b'USB1'
        mbr[0x1FE:0x200] = b'\x55\xaa'
        d.write(mbr + bytes(2047 * 512))
        struct.pack_into('<I', vol0, 0x1C, 2048)
        d.write(vol0)
        n = 1
        while True:
            buf = s.read(1 << 22)
            if not buf:
                break
            if n <= 6 < n + len(buf) // 512:   # backup boot sector
                off = (6 - n) * 512
                b = bytearray(buf)
                struct.pack_into('<I', b, off + 0x1C, 2048)
                buf = bytes(b)
            d.write(buf)
            n += len(buf) // 512
    with open(a.out, 'rb') as f:
        fs = fat32.Fat32(f)
        meta = fs.read_file('/apps/project+/meta.xml')
        gct = fs.read_file('/Project+/RSBE01.GCT')
        cfg = fs.read_file('/Project+/launcher/config.xml')
    adds = [(meta_usb(meta), '/apps/project+/meta.xml')]
    if not a.no_usbfs:
        adds.append((gct_with_usbfs(gct, code), '/Project+/RSBE01.GCT'))
    if a.plugin:
        adds.append((a.plugin.read_bytes(), '/Project+/pf/plugins/PPOnline.rel'))
    if a.autoboot:
        assert b'<autoBoot>false</autoBoot>' in cfg
        adds.append((cfg.replace(b'<autoBoot>false</autoBoot>', b'<autoBoot>true</autoBoot>'), '/Project+/launcher/config.xml'))
    for line in patch_sd.patch_image(a.out, adds):
        print(line)
    if a.files_out:
        for data, p in adds:
            if p.endswith('config.xml'):
                continue
            t = a.files_out / p.lstrip('/')
            t.parent.mkdir(parents=True, exist_ok=True)
            t.write_bytes(data)
            print('wrote', t)

if __name__ == '__main__':
    main()
