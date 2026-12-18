"""Brawl Mod Loader loader.dol (USB Loader GX based): accept the launcher's codespath "usb:/..."
(libfat name) by rewriting it to the loader's own name for the first USB partition, "usb1:/...".

The loader builds two paths from -codespath=<p>:  "%s/launcher/" (loader.cfg) and "%s/" (codes,
RSBE01.GCT). Patched: the argument pointer skips the 3 letters "usb" and the two format strings
become "usb1%s/launcher/" and "usb1%s/" (new strings over the unused Nintendont r1218 message).
Only valid for a usb: codespath (USB-only package).
  py -3.12 patch_loader.py loader.dol loader_usb.dol"""
import hashlib, struct, sys
src, dst = sys.argv[1:3]
d = bytearray(open(src, 'rb').read())
assert hashlib.sha256(d).hexdigest() == '2e03afac0c83289660f6d3c25ba32b1fc0c1c83aadaf378e3b88a182d74e9edd'
TEXT0 = 0x80B00000 - 0x100          # text section 0: addr 0x80B00000 at file 0x100
DATA0 = 0x80CC4100 - 0x1C4200       # data section 0: addr 0x80CC4100 at file 0x1C4200
def put(addr, base, old, new):
    o = addr - base
    assert d[o:o + len(old)] == old, hex(addr)
    d[o:o + len(new)] = new
def ins(addr, old, new):
    put(addr, TEXT0, struct.pack('>I', old), struct.pack('>I', new))
def ha(a): return ((a + 0x8000) >> 16) & 0xFFFF
def lo(a): return a & 0xFFFF
S1, S2 = 0x80CF9510, 0x80CF9530
msg = b'USB Loader GX r1218 is required for Nintendont Alpha v0.1.'
put(0x80CF950A, DATA0, msg, b'\0' * 6 + b'usb1%s/launcher/\0'.ljust(32, b'\0') + b'usb1%s/\0'.ljust(len(msg) - 38, b'\0'))
ins(0x80B91BBC, 0x3B03000B, 0x3B03000E)                      # addi r24,r3,0xb -> 0xe (skip "usb")
ins(0x80B91BC0, 0x3CA080D0, 0x3CA00000 | ha(S1))             # lis r5, hi(S1)
ins(0x80B91BC8, 0x38A58A68, 0x38A50000 | lo(S1))             # addi r5, r5, lo(S1)
ins(0x80B91BDC, 0x3CA080D0, 0x3CA00000 | ha(S2))
ins(0x80B91BE8, 0x38A58D96, 0x38A50000 | lo(S2))
# "-sdmode=1" (Brawl from the disc drive) was only honoured when the loader itself was started
# from sd:. Honour it from usb: too (the launcher passes it only for disc mode).
ins(0x80B91B60, 0x40A20038, 0x60000000)                      # bne skip -> nop

# Hand the cIOS USB storage fd over to the game. d2x refuses IOS_Open("/dev/usb2") once the game's
# ES_DIVerify ran (stealth), but ioctls on an fd opened before keep working. So:
#  - just before the Ocarina code search (after the last IOS reload, before Disc_Open/DIVerify),
#    call the loader's own USBStorage2_Init(0) (0x80BD1AC4): opens /dev/usb2 and sends UMS_INIT if
#    the loader has not already done so (USB mode already has it open);
#  - USBStorage2_Deinit (0x80BD1948) no longer closes that fd at "Shutting down devices".
# The game-side driver finds the fd by probing fds 0..31 with UMS_GET_CAPACITY.
HOOK = 0x80CF97C8                        # code over the unused "couldn't verify Nintendont" prompt
GPRINTF, USB2INIT = 0x80BBF36C, 0x80BD1AC4
def b(frm, to, link):
    off = (to - frm) & 0x03FFFFFC
    return 0x48000000 | off | (1 if link else 0)
# In disc mode (-sdmode=1) the loader mounts only SD; mount the USB partitions too
# (DeviceHandler::Instance() 0x80B9E1FC, MountAllUSB(this, false) 0x80B9E69C), so the codes are
# found on usb1:. In USB mode (game on usb:/wbfs) nothing is remounted.
INSTANCE, MOUNTUSB = 0x80B9E1FC, 0x80B9E69C
code = [0x9421FF70, 0x7C0802A6, 0x90010094, 0xBC610008,   # stwu r1,-0x90(r1); mflr r0; stw r0,0x94(r1); stmw r3,8(r1)
        0x38600000, None,                                 # li r3,0; bl USBStorage2_Init
        0x3D2080D6, 0xA9290512, 0x2C090001, 0x40820010,   # lis r9,0x80D6; lha r9,0x512(r9) (sdmode); cmpwi r9,1; bne +16
        None, 0x38800000, None,                           # bl Instance; li r4,0; bl MountAllUSB
        0xB8610008, 0x80010094, 0x7C0803A6, 0x38210090,   # lmw r3,8(r1); lwz r0,0x94(r1); mtlr r0; addi r1,r1,0x90
        0x4CC63182, None]                                 # crclr 6; b gprintf
# Fd hand-off: store "USB2" + the loader's /dev/usb2 fd at 0x80002FF0/4 (free Gecko low memory,
# below 0x80003000; the codelist is elsewhere), flushed to RAM. usbdrv reads it there.
STORE = 0x80CF9C9C                       # over the unused "couldn't write Nintendont config" prompt
store = [0x7C0802A6, 0x9421FFF0, 0x90010014,              # mflr r0; stwu r1,-0x10(r1); stw r0,0x14(r1)
         0x38600000, b(STORE + 16, USB2INIT, True),       # li r3,0; bl USBStorage2_Init
         0x3D4080D3, 0x814AB3E8,                          # lis r10,0x80D3; lwz r10,-0x4C18(r10)  (fd)
         0x3D208000, 0x3D605553, 0x616B4232,              # lis r9,0x8000; lis r11,0x5553; ori r11,r11,0x4232
         0x91692FF0, 0x91492FF4,                          # stw r11,0x2FF0(r9); stw r10,0x2FF4(r9)
         0x39892FF0, 0x7C0060AC, 0x7C0004AC,              # addi r12,r9,0x2FF0; dcbf 0,r12; sync
         0x80010014, 0x7C0803A6, 0x38210010, 0x4E800020]  # lwz r0,0x14(r1); mtlr r0; addi r1,r1,0x10; blr
old_cfg = b"USB Loader GX couldn't write Nintendont config file. Launch Nintendont anyway?"
put(0x80CF9C9B, DATA0, old_cfg, (b'\0' + b''.join(struct.pack('>I', w) for w in store)).ljust(len(old_cfg), b'\0'))
code[4] = 0x60000000
code[5] = b(HOOK + 20, STORE, True)
code[10] = b(HOOK + 40, INSTANCE, True)
code[12] = b(HOOK + 48, MOUNTUSB, True)
code[18] = b(HOOK + 72, GPRINTF, False)
old_msg = b"USB Loader GX couldn't verify Nintendont boot.dol file. Launch this boot.dol anyway?"
blob = b'\0\0' + b''.join(struct.pack('>I', w) for w in code)
put(0x80CF97C6, DATA0, old_msg, blob.ljust(len(old_msg), b'\0'))
ins(0x80BCF3A0, b(0x80BCF3A0, GPRINTF, True), b(0x80BCF3A0, HOOK, True))   # Ocarina gprintf -> hook
ins(0x80BD1968, b(0x80BD1968, 0x80C80E94, True), 0x60000000)              # USBStorage2_Deinit: no IOS_Close
open(dst, 'wb').write(d)
print('sha256', hashlib.sha256(d).hexdigest())
