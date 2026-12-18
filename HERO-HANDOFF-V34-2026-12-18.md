# Hero88go → Seimy | Brawl Online for Wii v34 (USB only)

**Live:** v34 (`wii-321-g4-c34`, commit `acf1378` on `crossplay/input-session`), Game 4. Signed `boot.dol` SHA-256 `6c9e6f1e…`.
**Your lab branch** `lab/seimy-v33-usb-selector` (v34 to v38 LAB) is untouched. v34 public takes two things from it: `media.h` and the launcher warning idea.

## 1. What to do on your Wii now

Your Wii runs v38 LAB. LAB builds are `START_TEST` builds: they never touch the network, so they can never update themselves. You don't need to copy anything to the USB or SD:

1. Download **BrawlOnlineForWii-Repair.exe**: https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-repair-v34
2. Wii: open Homebrew Channel with internet. Its IP is shown top right.
3. PC: run the exe, type that IP, press **Enviar / Send**.
4. The Wii receives the signed v34 over Wi-Fi (Wiiload), installs it into `apps/brawl-wii-check` on the USB and restarts itself.
5. Open Brawl Online for Wii once more from Homebrew Channel (so `<ahb_access/>` applies). Then press A on Start.

Expected on screen: USB row "US header and part sizes OK", no "Launcher missing", Start info "Project+ on USB / Brawl from USB".

**If it fails:** take a photo of the screen after Start, and note how far it gets (loader text, black screen, error screen, vanilla Brawl menus, Project+ menus).

## 2. Root causes found (v33 and v34)

| Symptom on the Wii | Cause | Fixed in |
|---|---|---|
| "An error has occurred" (disc screen) with Brawl on USB WBFS | libogc `USB_Deinitialize` in the loader (`0x80C87AC8`) sends SHUTDOWN and `IOS_Close` to the fds its ven/hid hosts got under the **old** IOS. After the reload into cIOS 249 the USB drive (`/dev/usb2`) gets the same number as the stale hid fd (4). So the loader shut down and closed the USB drive just before Brawl started. Brawl then opened `/dev/di` as fd 4, and `usbdrv` sent UMS commands to the disc drive. | v33: `usb-only/handoff/handoff.c` sets any libogc host fd equal to the handed-over fd to -1. Host structs live in MEM2 at `*(r13+1212)` and `*(r13+1216)`, fd at +768. |
| "Partial scan. Check drive." | Nintendont GameCube ISOs in `/games`: no Wii magic, so the scan was marked partial | v34: your `media.h` (GameCube magic at 0x1C is skipped) |
| "Launcher missing. Check boot.dol on SD." | The separate Project+ launcher was checked even though Start runs the integrated `loader.dol` | v34: only checked when `apps/brawl-wii-check/loader.dol` is absent |
| Wii stuck on a LAB build | LAB builds have no network | v34: build tag `BOWII-BUILD-TAG:N;` plus `folderCurrent()` in `main.cpp`. If the folder `boot.dol` has no tag or another number, the update check asks the server from `Build-1`, and the current signed release is reinstalled (signature checked, normal restart). The Wiiload repair exe gets the public build running once. |

About "always launches vanilla / USB (Brawl) SD (boot)": in the lab, v33 and v34 pass `RSBE01 -codespath=usb:/Project+`. The loader logs `Ocarina: Searching codes...usb1:/Project+/RSBE01.gct`, and the game reads `common2.pac` through the USB. Vanilla menus mean `usbdrv` had no working USB fd. That was the v33 bug above, so a v32 or earlier run shows exactly that.

## 3. The lab: Dolphin streaming Brawl from USB WBFS (no SD, no disc)

Everything is in `usb-only/lab/` on branch `fix/ahb-access`:

- `dolphin-usb-wbfs-lab.patch`: full diff of the lab Dolphin against Brawl Online's Dolphin tree (`C:\BrawlLab\native`, commit `580a5e2`). It contains Codex's USB mass storage (`MassStorage.cpp`, `/dev/usb2` UMS) plus my WBFS streaming:
  - `DI.cpp` cIOS ioctls: `0xF9` SetFragList (wire format below), `0xF4`, `0xFA`, `0xFB` return success. After the disc is inserted, `SetDriveState(Ready)` is applied, because a d2x DI module serves the WBFS as a spun-up disc with no ID handshake.
  - Fragment list format: header `{u32 disc_size_sectors, u32 num, u32 max}`, then `num × {u32 disc_offset, u32 usb_sector, u32 count}` in 512-byte sectors. **The middle field is the USB sector, not the count.**
  - The image is opened with `SharedAccess::ReadWrite` in both MassStorage and DI, because `_tfopen_s` is exclusive.
  - IOS 249, 250 and 251 memory entries in `VersionInfo.cpp`.
  - Every IPC close is logged (`Closing fd N (device)`). That is how the fd 4 close was found.
  - Some HLE and Rollback lines in the diff come from the base tree moving on since the copy. Ignore them.
- `mk_fake_d2x_nand.py`: fake d2x titles (TMD, iosinfo `.app` and **ticket**: without the ticket `IOS_ReloadIOS` sees 0 views and never reloads).
- `mk_stream_image.sh` (WSL, mtools): 9.5 GB MBR/FAT32 image with the test USB files plus `wbfs/Super Smash Bros. Brawl [RSBE01]/RSBE01.wbfs + .wbf1`. Make the WBFS with `wit copy <iso> RSBE01.wbfs --wbfs --split --split-size 4G-32K --psel data`.
- `run_test_xfb.sh`: hidden, muted Dolphin. `DISC=` empties DefaultISO. `NANDEXTRA=<dir>` copies the fake NAND. `SLOTB=7` = USB Gecko.
- `streamrun.sh NAME`: builds the START_TEST app, writes it to `usbstream.raw`, runs with no SD and no disc. `NOBUILD=1` skips the build. `NAND=<dir>` picks the fake NAND.
- `gecko_listen.py OUT SECS`: captures the loader's own debug output (TCP 55020) when run with `SLOTB=7`, for example `Reading ID after setting fraglist`, `Boot with IOS`, `Jumping to game entrypoint`.

What to look for in `test/NAME/user/Logs/dolphin.log`:
`IOCTL_DI_SETFRAG: inserted USB WBFS disc RSBE01` → `[USBFS] USB drive on cIOS fd N` → `File Read (SD): /Project+/pf/system/common2.pac` → `[BO-Wii] CSE scene guard active`.

## 4. Results with v34 (lab)

| Setup | Result |
|---|---|
| USB only, Brawl WBFS, GameCube ISOs in /games, d2x 249 | USB row OK, no guard warning, `[USBFS]` fd 4, common2.pac from USB, plugin loaded |
| ModMii d2x 249 b56 / 250 b57 / 251 b38 | Loader boots with 249 base 56, plugin loaded |
| 249 b38 / 250 b57 / 251 b56 (forces a second reload to 251) | Hand-off reopens the USB (fd 3), plugin loaded |
| v33 before the fix | Hung on fd 4 (UMS sent to `/dev/di`) |
| USB package + disc, SD setup | Plugin loaded (regressions) |
| Real server: folder had v33, signed v34 launched directly | Folder became v34, `previous.dol` = v33, `installed.bin` = 34 |
| Host tests (CI set + `run_start_media.py` + tag check) | Pass |

Not proven: a real Wii. The repair exe was only tested against a fake Homebrew Channel listener (Wiiload 0.5 header, zlib payload). The Dolphin model of d2x matches the d2x sources in `C:\BrawlLab\d2x_*.c` (UMS ioctlv on any `/dev/usb2` fd, stealth blocks only new opens).

## 5. Rules for next changes

- Public numbering is `live + 1` (the release server issues the key per version), so LAB numbers will collide with public ones. Name lab builds `LAB-<date>` instead of `vN`.
- `START_TEST` builds have no network: install them only on a test card, or the Wii needs the repair exe again.
- Don't touch `0x80002FF8` (Project+ scratch). The hand-off writes only `0x80002FF0/4`.
- `usb-only/usbdrv/usbfs_codes.txt` has an uncommitted local change on Hero's side that is not part of v34. Leave it out unless you rebuild the GCT on purpose.
