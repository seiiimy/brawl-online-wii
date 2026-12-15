# USB-only Project+ (no SD card) · work in progress

Status (Dec 14 evening): **not working yet. Do not give it to players.**

Works in the emulated-USB Dolphin with no SD:
- HBC runs BML from `usb:/apps/project+` (`boot.dol` = BML as a DOL, `boot.elf` = BML; HBC prefers `boot.elf`).
- The patched `loader.dol` (`scripts/patch_loader.py`):
  - loads `usb1:/project+/RSBE01.GCT`;
  - honours sdmode from USB;
  - opens `/dev/usb2` + UMS_INIT before ES_DIVerify, and hands the fd over at 0x80002FF0.
- P+ codes from the USB GCT are applied.

Not working yet:
- The in-game USB driver (`usbdrv/usbdrv.c`, a Gecko C0 code appended after the final E0 of RSBE01.GCT) finds the fd and reads LBA 0.
- A buffer bug stops the FAT mount, so `common2.pac` still comes from DVD and the game crashes at boot.
- Next: fix the read buffer, then require a no-SD run to reach the P+ title with sy_core plugins and FPC reads served by the driver.

Hardware facts: see `hw_answers.txt` (d2x stealth blocks in-game `IOS_Open("/dev/usb2")`; ioctls on an fd opened before launch still work; use 32-byte-aligned MEM2 buffers).

Emulator: apply `dolphin-usb-storage.patch` to the Brawl Online Dolphin fork at upstream 580a5e2. It adds an emulated USB mass-storage device on `/dev/usb/ven` and `/dev/usb2`, with d2x-style stealth after DIVerify.
- Build with `scripts/build_dolphin.ps1`.
- Run with `DOLPHIN_USB_STORAGE_IMAGE=<raw FAT32 image>` and `DOLPHIN_STOCK_LAUNCHER=1`.
- `scripts/run_test.sh NAME IMAGE DOL SECONDS` runs hidden and muted with SD off.
