"""Minimal ELF32 big-endian -> DOL converter (PT_LOAD segments; X segments become text)."""
import struct, sys
src, dst = sys.argv[1:3]
e = open(src, 'rb').read()
assert e[:4] == b'\x7fELF'
entry, phoff = struct.unpack_from('>II', e, 0x18)
phentsize, phnum = struct.unpack_from('>HH', e, 0x2A)
texts, datas, bss_lo, bss_hi = [], [], None, None
for i in range(phnum):
    p_type, p_off, p_vaddr, p_paddr, p_filesz, p_memsz, p_flags, p_align = struct.unpack_from('>8I', e, phoff + i * phentsize)
    if p_type != 1 or p_memsz == 0:
        continue
    if p_filesz:
        (texts if p_flags & 1 else datas).append((p_vaddr, e[p_off:p_off + p_filesz]))
    if p_memsz > p_filesz:
        lo, hi = p_vaddr + p_filesz, p_vaddr + p_memsz
        bss_lo = lo if bss_lo is None else min(bss_lo, lo)
        bss_hi = hi if bss_hi is None else max(bss_hi, hi)
assert len(texts) <= 7 and len(datas) <= 11, (len(texts), len(datas))
hdr = bytearray(0x100)
body = bytearray()
off = 0x100
def put(slot, addr, data):
    global off
    struct.pack_into('>I', hdr, 4 * slot, off)
    struct.pack_into('>I', hdr, 0x48 + 4 * slot, addr)
    struct.pack_into('>I', hdr, 0x90 + 4 * slot, len(data))
    body.extend(data + b'\0' * (-len(data) % 32))
    off = 0x100 + len(body)
for i, (a, d) in enumerate(texts): put(i, a, d)
for i, (a, d) in enumerate(datas): put(7 + i, a, d)
if bss_lo is not None:
    struct.pack_into('>II', hdr, 0xD8, bss_lo, bss_hi - bss_lo)
struct.pack_into('>I', hdr, 0xE0, entry)
open(dst, 'wb').write(hdr + body)
print('entry %08x, %d text, %d data' % (entry, len(texts), len(datas)))
