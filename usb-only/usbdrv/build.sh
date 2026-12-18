#!/bin/bash
# Build the in-game USB block driver blobs and the Gecko C0 installer.
set -e
cd "$(dirname "$0")"
B=/c/msys64/clang64/bin
$B/clang.exe --target=powerpc-unknown-eabi -mcpu=750 -Os -ffreestanding -fno-builtin -nostdlib -fno-pic -ffunction-sections -fdata-sections -c usbdrv.c -o usbdrv.o
$B/clang.exe --target=powerpc-unknown-eabi -fuse-ld=lld -nostdlib -Wl,-T,link.ld -static usbdrv.o -o usbdrv.elf
$B/llvm-objcopy.exe -O binary --only-section=.blobA usbdrv.elf blobA.bin
$B/llvm-objcopy.exe -O binary --only-section=.blobB usbdrv.elf blobB.bin
py -3.12 mkgecko.py blobA.bin blobB.bin usbfs_codes.bin usbfs_codes.txt
