"""Fake d2x cIOS titles for the lab Dolphin NAND (TMD + iosinfo .app + ticket), so USB Loader GX
based loaders (Project+ loader.dol) take their d2x path. Copy the output into <user>/Wii/ (the
runner does it with NANDEXTRA=<dir>).

  mk_fake_d2x_nand.py OUT_DIR 249:57              (single d2x 249, base 57)
  mk_fake_d2x_nand.py OUT_DIR 249:56 250:57 251:38  (ModMii layout)
  mk_fake_d2x_nand.py OUT_DIR 249:38 250:57 251:56  (forces a second reload, to 251, for Brawl)
The ticket matters: without it libogc's IOS_ReloadIOS sees 0 ticket views and never reloads."""
import hashlib, os, struct, sys
out = sys.argv[1]
for spec in sys.argv[2:]:
    slot, base = map(int, spec.split(':'))
    tid = 0x0000000100000000 | slot
    root = f'{out}/title/00000001/{slot:08x}/content'; os.makedirs(root, exist_ok=True)
    info = struct.pack('>IIII', 0x1ee7c105, 1, 11, base) + b'd2x'.ljust(16, b'\0') + b'v11'.ljust(16, b'\0')
    t = bytearray(0x1E4 + 36); struct.pack_into('>I', t, 0, 0x00010001)
    t[0x140:0x180] = b'Root-CA00000001-CP00000004'.ljust(0x40, b'\0')
    struct.pack_into('>Q', t, 0x18C, tid); struct.pack_into('>I', t, 0x194, 1)
    struct.pack_into('>H', t, 0x1DC, 21011); struct.pack_into('>H', t, 0x1DE, 1)
    struct.pack_into('>IHHQ', t, 0x1E4, 0, 0, 1, len(info)); t[0x1E4 + 16:0x1E4 + 36] = hashlib.sha1(info).digest()
    open(root + '/title.tmd', 'wb').write(t); open(root + '/00000000.app', 'wb').write(info)
    d = f'{out}/ticket/00000001'; os.makedirs(d, exist_ok=True)
    k = bytearray(0x2A4); struct.pack_into('>I', k, 0, 0x00010001)
    k[0x140:0x180] = b'Root-CA00000001-XS00000003'.ljust(0x40, b'\0')
    struct.pack_into('>Q', k, 0x1D0, 0x0001000000000001 | (slot << 16)); struct.pack_into('>Q', k, 0x1DC, tid)
    struct.pack_into('>H', k, 0x1E4, 0xFFFF); struct.pack_into('>H', k, 0x1E6, 21011); k[0x222:0x262] = b'\xff' * 0x40
    open(f'{d}/{slot:08x}.tik', 'wb').write(k)
print('ok')
