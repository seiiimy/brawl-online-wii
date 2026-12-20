# Wii Menu channel

channel/channel.wad is the Brawl Online channel (title 00010001-BOWI, region free, IOS58). The launcher carries it inside the signed boot.dol and adds it on the first start with hardware access. See console/channel_install.h. Nothing extra is copied to the SD or USB.

- Start on the tile runs apps/brawl-wii-check/boot.dol from SD, else from USB. With neither it returns to the Wii Menu.
- apps/brawl-wii-check/channel.txt records the last attempt. channel.ver records the version added, so a channel deleted by the player is not added again. Delete channel.ver to add it again.
- A Wii without IOS58 is skipped, because the Wii Menu cannot start the channel there.

## Rebuild

1. `bash build.sh` compiles forwarder.c and stub.S with devkitPPC. Use CHANNEL_FLAGS=-DTRACE for log lines in Dolphin.
2. `py -3.12 build.py` (pycryptodome) packs the banner, icon, sound and forwarder into ../channel.wad.
3. Raise VERSION in build.py with every change. The launcher replaces only an older channel.

## Two requirements that are easy to miss

- IOS starts the program at physical 0x3400 in real mode, so stub.S must be there and every section must be 32-byte aligned. A DOL that only starts at 0x80004000 stops on its first instruction.
- An IOS reload takes hardware access away, and Project+'s loader needs it. The forwarder reloads only for USB, after patching ES in memory to keep the access.

sound.bin is the Wii Menu sound from the Brawl disc's own channel banner.
