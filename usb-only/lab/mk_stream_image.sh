#!/bin/bash
# Build usbstream.raw: MBR + FAT32 (32K clusters) with the start23 usb.raw files and Brawl as split WBFS.
set -e
export MTOOLS_SKIP_CHECK=1
SRC=/mnt/c/BrawlLab/start23/usb.raw
IMG=/mnt/c/BrawlLab/start23/usbstream.raw
W=/mnt/c/BrawlLab/usbonly/wbfs_tmp
rm -f $IMG
truncate -s 9728M $IMG
echo 'start=2048, type=c' | sfdisk -q $IMG
cat > ~/.mtoolsrc_bo <<RC
drive s: file="$SRC" offset=1048576
drive d: file="$IMG" offset=1048576
mtools_skip_check=1
RC
export MTOOLSRC=~/.mtoolsrc_bo
mformat -i $IMG@@1048576 -F -c 64 -h 255 -s 63 -T $((9728*2048-2048)) -v BRAWLUSB ::
mcopy -s s:/apps s:/Project+ s:/private d:/
mmd d:/wbfs "d:/wbfs/Super Smash Bros. Brawl [RSBE01]"
mcopy $W/RSBE01.wbfs $W/RSBE01.wbf1 "d:/wbfs/Super Smash Bros. Brawl [RSBE01]/"
mdir -/ d:/wbfs | tail -8
mdir d:/ | tail -3
echo IMAGE_OK
