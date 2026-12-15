# USB-only Project+ (no SD card)

Status (Dec 14 night): **passes in the emulated-USB Dolphin. Real-Wii test pending (Seimy).**
Download: private prerelease `usb-only-test-1` (BrawlOnlineWii-USB.zip, SHA-256 c6d41642c621dafd4ad55192a987018f9e60a0e6133b90327130cfbd6ab17052).
It is Project+ 3.2.1 Lite with the changed files below, plus Game 4 (`PPOnline.rel` 2e19b4a5...).

| Stage | SD access in stock P+ | Fix |
|---|---|---|
| Launcher | `boot.dol` is a stub that chainloads `sd:/apps/project+/boot.elf` | Ship BML as both `boot.elf` and `boot.dol`. `meta.xml` sets `codespath=usb:/project+` |
| Loader | codespath `usb:` invalid (partition is `usb1:`); sdmode honoured only from SD; disc mode mounted SD only | `scripts/patch_loader.py` rewrites to `usb1:`, honours sdmode, mounts USB. It opens `/dev/usb2` + UMS_INIT before ES_DIVerify, keeps the fd, writes "USB2"+fd at 0x80002FF0 |
| Plugins + in-game files | Brawl FAT layer → SD driver table 0x8041F3B8 | GCT code after the final E0 swaps in a USB block driver (`usbdrv/usbdrv.c`) using only the handed-over fd. 32-byte-aligned MEM2 bounce buffer. P+ SDHC patches (FilePatchCode.asm writes at 803EEA20/EB6C/EC1C/ED68, hook 803EEE18) are redirected to scratch 0x80002FF8 / 0x803EE8D0 |

`scripts/build_package.py` rebuilds the package from clean Lite files.

Proof run t48 (no SD inserted):
- `Opening /dev/usb2 (fd 6)` → `ES_DIVerify` → `[USBFS] USB drive on cIOS fd 6`.
- 64 FPC file reads incl. `common2.pac` and `BOOST.GCT`.
- Syringe loads AsyncRSP, lavaInjectLoader, lavaNeutralSpawns and PPOnline.
- 3640 UMS sector reads, no exceptions, FAT clean.
- Reaches P+'s save-file prompt.

Only a real Wii can prove:
1. Game streaming from usb:/wbfs via cIOS 249 while the driver uses the same fd.
2. In WBFS mode the loader's already-open fd is the one handed over.
3. 0x80002FF0-FF8 untouched on hardware.
4. No launcher USB mount race at first boot.
5. HBC starts boot.elf from USB.

Known gap: Brawl Online Wii Check writes to `sd:/`, so it cannot update a USB-only setup yet. Making it USB-aware is the next task.

Emulator: apply `dolphin-usb-storage.patch` to the Brawl Online Dolphin fork at upstream 580a5e2.
- Build: `scripts/build_dolphin.ps1`.
- Run with `DOLPHIN_USB_STORAGE_IMAGE=<raw image>` and `DOLPHIN_STOCK_LAUNCHER=1`.
- `scripts/run_test.sh NAME IMAGE DOL SECONDS` runs hidden and muted with SD off. Like d2x, it refuses `IOS_Open("/dev/usb2")` after DIVerify.

Hardware notes: `hw_answers.txt`.
