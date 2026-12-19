# Hero88go → Seimy | Brawl Online for Wii v37 and v38 (USB only)

**Live:** v37 (`wii-321-g4-c37`, commit `0456f45` on `crossplay/input-session`), Game 4 unchanged. `main` now contains everything on the live branch plus the lab kit.
**Your work:** v35 (your merge, PR #10) is the base. v36 and v37 build on it. Your branches `lab/seimy-v33-usb-selector` and `review/hero-v34-seimy-r47-usb` are untouched.


## 0. v38 (latest, `0352685`, `wii-321-g4-c38`): v37 was still black on your Wii

The lab never fails a read, so the likeliest hardware-only cause is a d2x sector read that fails (returns 1) while d2x also streams Brawl from the same drive. The driver tried 3 times back to back, returned an error, and Project+ waited forever.

- Reads now get up to 32 tries, 5 ms apart.
- When a USB read still fails, or the hand-off or capacity is bad, the game **stops with Brawl's `OSFatal` on screen** (white text on red), the same way your diagnostic builds did:
  - `BO USB read error <result> <lba> <count>`: the read failed 32 times. Lab next step: concurrency with the DI stream.
  - `BO USB no USB from loader <mark> <fd> 0`: the hand-off at `0x80002FF0` is missing.
  - `BO USB capacity <fd> <n> <sector size>`: `UMS_GET_CAPACITY` failed on the handed fd.
- GCT `61e8f0bd`, 105096 bytes. The app upgrades `d0debe3a` and the older ones.
- **If it is still black with no red screen:** the hang is not a failed read. It is either an IOS call that never returns, or something outside the driver. Report how long it stays black and whether the Wii Remote light/disc slot shows activity.

## 1. On your Wii

Open Brawl Online for Wii with internet from Homebrew Channel. It updates itself to v37 and restarts. Then press A on Play/Start.

- If `apps/brawl-wii-check` holds a LAB build (no network), use `BrawlOnlineForWii-Repair.exe` again (https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-repair-v34). It sends the signed app over Wi-Fi, and the app installs the current release (v37).
- On first open the app fixes `Project+/RSBE01.GCT` on its own: "USB driver updated." (old USB GCT) or "Project+ codes restored." (any other file, kept as `RSBE01.lab`).
- If it still fails: take a photo of the screen, and send `apps/brawl-wii-check/start-test.txt` (if present) and `Project+/RSBE01.lab`.

## 2. The three blockers, in order

| Version | Symptom on your Wii | Cause | Fix |
|---|---|---|---|
| v33 | "An error has occurred" | libogc `USB_Deinitialize` in the loader closed stale ven/hid fds after the IOS 249 reload. The USB drive had the same fd number (4), so it was shut down and closed, then Brawl opened `/dev/di` as fd 4. | Hand-off sets a stale host fd equal to the USB fd to -1 (`usb-only/handoff/handoff.c`) |
| v36 | `800264EC` / DAR `0x20`, LR `8057f2b0` (your photo) | Project+ could not read `pf/system/common2.pac` through the in-game driver, Brawl used the disc copy, Syriinge never loaded. Your V45 was the only hardware test that read common2.pac correctly, and it exposed the FAT32 volume directly. | The driver finds the first FAT32 partition in the MBR (a drive with no partition table stays at 0) and gives PrFILE2 the volume: every sector is offset, sector 0 reads report hidden sectors 0, and the boot sector is never written. |
| v37 | Endless black screen, no exception (after v36) | PrFILE2 writes a directory sector each time Project+ opens a file (last-access dates: 72 writes in one lab boot, all in `pf/system`, `pf/plugins`, `pf/menu`, `pf/info/costumeslots`...). On your Wii a game-side write through the cIOS does not complete (your W46 stopped on one), so PrFILE2 waited forever. | `drv_write` reports the sectors done without touching the drive. The game never changes the USB. Replays and saves made in game are not kept (known limit). |

Also in v36 and v37, the app restores the shipped USB GCT over anything else. Project+'s 102104-byte code prefix is embedded (`console/usb_gct_prefix.h`). `upgradeUsbGct` accepts `3e66dcbd`, `68803b76` (v31) and `f61e336a` (v36). Current GCT: `d0debe3a`, 104744 bytes.

**Hard limit found:** Project+'s code area ends at `0x80580000` (loader: "Ocarina codes applied to 0x80566528 size: 105176"). A GCT over about 105184 bytes silently loses the driver: no `[USBFS]` line, disc fallback. My first v36 driver was 105320 bytes and failed only because of this. Check the size after any driver change.

## 3. What did NOT explain the failure (tested, all pass with the old v35 driver)

On a lab copy of your drive layout (`usb-only/lab/mk_seimy_layout.py`: partition at LBA 36224, 241791616 sectors, 64 sectors per cluster, Project+ more than 10 GB in):
- hidden-sectors field wrong (0)
- MBR starting with a jump (`EB 58 90`)
- an empty SD card inserted
- ModMii d2x 249 b56 / 250 b57 / 251 b38, and a forced second reload into 251
- cache coherency: Brawl's `IOS_Ioctlv` (`0x80213090` → `0x80212e70`) flushes every vector and converts addresses itself

So the lab never reproduced your crash with standard bytes. v36 and v37 follow your hardware results (V45 reads, W46 write).

## 4. v37 lab results (Dolphin streaming Brawl from USB WBFS, no SD, no disc)

| Setup | Result |
|---|---|
| Your layout, GCT upgraded from 68803b76 | volume 241791616 sectors, common2.pac from USB, plugin loaded, **0 USB writes** |
| Standard USB (partition 2048) | volume 19920896 sectors, plugin loaded, 0 writes |
| USB package + disc | plugin loaded, 0 writes |
| SD setup | plugin loaded |
| CI host tests + `run_start_media.py` | pass |

Not proven: a real Wii. Not tested on v37: Direct match and rematch.

## 5. Lab kit (`usb-only/lab/`, on `main` and the live branch)

- `dolphin-usb-wbfs-lab.patch`: full diff against Brawl Online's Dolphin tree (`C:\BrawlLab\native`, `580a5e2`). It contains:
  - USB mass storage (`/dev/usb2` UMS) and DI cIOS ioctls. `0xF9` frag list on the wire is `{u32 disc_size, num, max}` then `{disc_offset, usb_sector, count}`. `SetDriveState(Ready)` is applied after insert.
  - IOS 249/250/251 memory entries, every IPC close logged, and the image opened with shared access.
- `mk_fake_d2x_nand.py OUT 249:56 250:57 251:38`: TMD, iosinfo and **ticket**. Without the ticket the IOS reload silently fails.
- `mk_stream_image.sh` (standard 9.5 GB image) and `mk_seimy_layout.py SRC OUT [--hidden N]` (your layout, sparse).
  - **Never use `f.truncate()` to size an image on Windows**: it writes zeros and filled C: twice. The script uses `SetEndOfFile` on a sparse handle.
- `streamrun.sh NAME` with `IMG=`, `NAND=`, `DOLSRC=`, `NOBUILD=1`, `SLOTB=7` (USB Gecko). `gecko_listen.py OUT SECS` captures the loader's own log on port 55020.
- `seimy_matrix.sh`, `sd_matrix.sh`, `mbr_matrix.sh`: the exact runs listed above.
- `run_test_xfb.sh`: hidden, muted Dolphin. `DISC=` means no disc, `SDON=True SDRAW=...` inserts an SD image.

Log lines to look for: `IOCTL_DI_SETFRAG: inserted USB WBFS disc RSBE01` → `[USBFS] USB drive on cIOS fd N: <volume sectors>` → `File Read (SD): /Project+/pf/system/common2.pac` → `[BO-Wii] CSE scene guard active`, and `grep -c "UMS write"` = 0.

## 5b. If v37 still fails on your Wii

1. **Photo shows `800264EC` again:** the driver did not read Project+. Check that `RSBE01.GCT` is `d0debe3a` and that `Project+` sits on the first FAT32 partition.
2. **Black screen:** next suspects are a `pf` file read that fails mid-boot (d2x returns 1 on a failed sector read; the driver retries 3 times), and reads competing with the WBFS stream. Your R47 overlay idea (RAM write-back for directory sectors) is the more complete version of the v37 no-write rule, if something in game must see its own writes.
3. Keep test GCTs out of `Project+/RSBE01.GCT`, or the app will restore it (by design). Use a separate app folder for R-series tests, as you did with R47.

## 6. Repo state

- `crossplay/input-session` (live, publishes): v37.
- `main`: merged from the live branch (no force push) and includes this handoff, the v34 handoff and the lab kit.
- Public versions are always live+1 (`hosted.py configure`). Name lab builds `LAB-<date>`.
