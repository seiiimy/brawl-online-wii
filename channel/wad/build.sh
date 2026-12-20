#!/bin/bash
# Compile the channel's forwarder (devkitPPC, libogc). Then run: py -3.12 build.py (needs pycryptodome)
set -euo pipefail
cd "$(dirname "$0")"
export DEVKITPRO="${DEVKITPRO:-/opt/devkitpro}"
export PATH="$DEVKITPRO/devkitPPC/bin:$DEVKITPRO/tools/bin:$PATH"
mkdir -p build
powerpc-eabi-gcc -O2 -Wall ${CHANNEL_FLAGS:-} -mcpu=750 -meabi -mhard-float -mrvl -DGEKKO -DHW_RVL -ffunction-sections -fdata-sections \
  -I"$DEVKITPRO/libogc/include" forwarder.c stub.S -Wl,--gc-sections -Wl,--section-start,.stub=0x80003400 \
  -L"$DEVKITPRO/libogc/lib/wii" -lfat -logc -lm -o build/forwarder.elf
elf2dol build/forwarder.elf build/forwarder.dol
powerpc-eabi-readelf -lW build/forwarder.elf | grep -E "LOAD|Entry"
