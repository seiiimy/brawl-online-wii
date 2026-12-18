#!/bin/bash
# Rebuild handoff.bin and console/usb_handoff.h (devkitPPC on PATH). Linked over neek-only messages
# of loader_usb.dol at 0x80CF9D2C. The hook must call the handoff symbol, which is not the first
# function in the blob: its offset is written to the header.
set -e; cd "$(dirname "$0")"
powerpc-eabi-gcc -O1 -mcpu=750 -meabi -mhard-float -ffreestanding -fno-builtin -nostdlib -fno-pic -mno-sdata -c handoff.c -o handoff.o
powerpc-eabi-ld -Ttext=0x80CF9D2C -e handoff handoff.o -o handoff.elf
powerpc-eabi-objcopy -O binary -j .text handoff.elf handoff.bin
entry=$(powerpc-eabi-nm handoff.elf | awk '$3=="handoff"{print $1}')
size=$(stat -c %s handoff.bin)
test "$size" -le 860
python3 - "$entry" <<'PY'
import sys
b=open('handoff.bin','rb').read(); entry=int(sys.argv[1],16)-0x80CF9D2C
assert 0<=entry<len(b) and entry%4==0
open('../../console/usb_handoff.h','w',newline='\n').write(
 '#pragma once\n// Built by usb-only/handoff/build.sh from handoff.c, linked at 0x80CF9D2C.\n'
 '// Patched into loader_usb.dol in memory by start::boot(); see the comment in handoff.c.\n'
 'static const unsigned usbHandoffEntry=%d;   // offset of handoff() in the blob\n' % entry +
 'static const unsigned char usbHandoff[]={'+','.join('0x%02x'%x for x in b)+'};\n')
print('entry offset',entry,'size',len(b))
PY
