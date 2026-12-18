"""Copy a libogc DOL and pre-fill its __argv block (entry+8), as the Homebrew Channel does,
so Dolphin's direct DOL boot passes argv[0] (and extra args). The command line goes in a new
data section at 0x80002E00 (low memory, not touched before crt0 reads it).
  py -3.12 dol_argv.py IN.dol OUT.dol "usb:/apps/project+/boot.dol" [arg ...]"""
import struct, sys
src, dst, *args = sys.argv[1:]
d = bytearray(open(src, 'rb').read())
entry = struct.unpack_from('>I', d, 0xE0)[0]
CMD = 0x80002E00
cmd = b''.join(a.encode() + b'\0' for a in args) + b'\0'
cmd += b'\0' * (-len(cmd) % 32)
# locate entry in a text section
for i in range(7):
    off, addr, size = (struct.unpack_from('>I', d, o + 4 * i)[0] for o in (0, 0x48, 0x90))
    if size and addr <= entry < addr + size:
        p = off + entry - addr
        break
assert d[p + 4:p + 8] == b'_arg', 'no libogc argv block'
struct.pack_into('>III', d, p + 8, 0x5F617267, CMD, len(cmd))
# add data section
for j in range(11):
    if struct.unpack_from('>I', d, 0x90 + 4 * (7 + j))[0] == 0:
        break
else:
    raise SystemExit('no free data section')
off = len(d) + (-len(d) % 32)
d += b'\0' * (off - len(d)) + cmd
struct.pack_into('>I', d, 0x00 + 4 * (7 + j), off)
struct.pack_into('>I', d, 0x48 + 4 * (7 + j), CMD)
struct.pack_into('>I', d, 0x90 + 4 * (7 + j), len(cmd))
open(dst, 'wb').write(d)
print('argv:', args)
