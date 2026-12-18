"""Lab USB image with the layout of Seimy's drive: one type 0C partition at LBA 36224,
241791616 sectors, 64 sectors per cluster (about 128 GB, sparse on NTFS), Project+ placed past
the 4 GB byte offset behind an unwritten filler file. Files come from an existing lab image.

  py -3.12 mk_seimy_layout.py SRC.raw OUT.raw [--hidden N]
--hidden writes N into the boot sector's hidden-sectors field (default: the real start, 36224)
to model a formatter that left another value there.
"""
import argparse, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import fat32

START, SIZE, SPC = 36224, 241791616, 64
DISK = 250069680                      # a 128 GB stick
RESERVED, NFATS = 32, 2

def fat_sectors():
    clusters = (SIZE - RESERVED) // SPC
    return (clusters + 2) * 4 // 512 + 1

def format_image(path, hidden):
    import ctypes, msvcrt
    from ctypes import wintypes
    k32 = ctypes.WinDLL('kernel32', use_last_error=True)
    fs = fat_sectors()
    with open(path, 'w+b') as f:
        ret = wintypes.DWORD()
        if not k32.DeviceIoControl(wintypes.HANDLE(msvcrt.get_osfhandle(f.fileno())), 0x900C4,
                                   None, 0, None, 0, ctypes.byref(ret), None):
            raise SystemExit('could not mark the image sparse')
        f.flush()
        h = wintypes.HANDLE(msvcrt.get_osfhandle(f.fileno()))
        # Not f.truncate(): the C runtime extends a file by writing zeros, which fills the disk.
        if not (k32.SetFilePointerEx(h, ctypes.c_longlong(DISK * 512), None, 0) and k32.SetEndOfFile(h)):
            raise SystemExit('could not size the image')
        hi = wintypes.DWORD()
        k32.GetCompressedFileSizeW.restype = wintypes.DWORD
        lo = k32.GetCompressedFileSizeW(os.path.abspath(path), ctypes.byref(hi))
        if (hi.value << 32 | lo) > (64 << 20):
            f.truncate(0)
            raise SystemExit('image is not sparse: stopped before using disk space')
        mbr = bytearray(512)
        mbr[0x1BE:0x1CE] = bytes([0, 0xFE, 0xFF, 0xFF, 0x0C, 0xFE, 0xFF, 0xFF]) + struct.pack('<II', START, SIZE)
        mbr[510:512] = b'\x55\xaa'
        f.seek(0); f.write(mbr)
        bs = bytearray(512)
        bs[0:3] = b'\xEB\x58\x90'; bs[3:11] = b'MSWIN4.1'
        struct.pack_into('<HBHBHHBHHHII', bs, 11, 512, SPC, RESERVED, NFATS, 0, 0, 0xF8, 0, 63, 255, hidden, SIZE)
        struct.pack_into('<IHHIHH', bs, 36, fs, 0, 0, 2, 1, 6)
        bs[64] = 0x80; bs[66] = 0x29; struct.pack_into('<I', bs, 67, 0x5E1A1E1A)
        bs[71:82] = b'SEIMYLAYOUT'; bs[82:90] = b'FAT32   '; bs[510:512] = b'\x55\xaa'
        fsi = bytearray(512)
        fsi[0:4] = b'RRaA'; fsi[484:488] = b'rrAa'
        struct.pack_into('<II', fsi, 488, 0xFFFFFFFF, 3); fsi[510:512] = b'\x55\xaa'
        for base in (START, START + 6):
            f.seek(base * 512); f.write(bs)
            f.seek((base + 1) * 512); f.write(fsi)
        first = struct.pack('<III', 0x0FFFFFF8, 0x0FFFFFFF, 0x0FFFFFFF)   # media, reserved, root
        for k in range(NFATS):
            f.seek((START + RESERVED + k * fs) * 512); f.write(first)
        f.seek((START + RESERVED + NFATS * fs) * 512); f.write(b'\0' * SPC * 512)  # empty root

def copy_tree(src, dst, path='/'):
    for e in src.list_dir(src.lookup(path).first_cluster if path != '/' else src.root_cluster):
        if e.name in ('.', '..'):
            continue
        p = path.rstrip('/') + '/' + e.name
        if e.is_dir:
            dst.mkdir(p)
            copy_tree(src, dst, p)
        elif p.lower().endswith(('.wbfs', '.wbf1')):
            stream_file(src, dst, p, e)
        else:
            dst.write_file(p, src.read_file(p))

def stream_file(src, dst, p, e):
    """Large file: allocate the chain, then copy cluster by cluster (no full read into RAM)."""
    parts = [x for x in p.split('/') if x]
    dst.mkdir('/' + '/'.join(parts[:-1]))
    n = (e.size + dst.cluster_size - 1) // dst.cluster_size
    out = dst._alloc(n)
    sc = src.chain(e.first_cluster)
    left = e.size
    for s_c, d_c in zip(sc, out):
        chunk = src._read(src.cluster_offset(s_c), src.cluster_size)
        dst._write(dst.cluster_offset(d_c), chunk[:max(0, min(left, dst.cluster_size))].ljust(dst.cluster_size, b'\0'))
        left -= dst.cluster_size
    parent, name = dst._parent_of(p)
    dst._add_entry(parent, name, fat32.ATTR_ARCHIVE, out[0], e.size)

def main():
    a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out')
    a.add_argument('--hidden', type=int, default=START)
    o = a.parse_args()
    format_image(o.out, o.hidden)
    src = fat32.open_image(o.src)
    dst = fat32.open_image(o.out, writable=True)
    # 8 GB filler, never written (sparse): later files land past the 4 GB byte offset.
    for i in range(2):   # FAT32 files stop at 4 GB: two fillers
        size = (4 << 30) - dst.cluster_size
        filler = dst._alloc(size // dst.cluster_size)
        dst._add_entry(dst.root_cluster, f'filler{i}.bin', fat32.ATTR_ARCHIVE, filler[0], size)
    copy_tree(src, dst)
    dst.flush()
    pe = dst.lookup('/Project+/pf/system/common2.pac')
    print('common2.pac LBA', dst.cluster_offset(pe.first_cluster) // 512, 'issues', dst.check()[:3])

if __name__ == '__main__':
    main()
