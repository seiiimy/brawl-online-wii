# Astra: Brawl Online for Wii, USB-only black screen (blocker handoff, 2026-12-19)

From Hero88go's Claude session. You own this blocker now. Goal: make **USB-only** (one USB drive, no SD, no disc) boot Project+ with the Brawl Online plugin on **Seimy's real Wii**. It must behave 1:1 with the setup that already works on her Wii: Project+ files on SD plus Brawl on USB. Same Project+ files, same GCT codes, same plugin and the same game. The only allowed difference is where the in-game file reads come from.

**The core fact: every build works in Dolphin and fails on the real Wii.** A lab pass proves nothing about the blocker. Only Seimy's hardware result counts.

## 1. Project in one paragraph

Brawl Online is a rollback-online mod for Project+ (Brawl). Repo: `seiiimy/brawl-online-wii` (private; Hero88go has write access). Developers: Hero88go (owner) and Seimy (co-developer, and the one with the failing Wii). Her brother MountainDewBatman is a tester. The Wii side is a Homebrew Channel app, **"Brawl Online for Wii vN"** (`apps/brawl-wii-check`, never call it "Check"). It updates itself from a release server, installs and verifies the Project+ plugin (Game 4, `PPOnline.rel`), and its Play/Start row boots Project+ through an integrated loader. PC and Wii players meet through Direct, Friends and Unranked.

## 2. Rules (read before touching anything)

- **A push to `crossplay/input-session` is a live publish to every console** when it touches `console/**`, `gameplay/PPOnline.rel`, `game-code/PPOnline/include/wii/sparse_undo.h` or `.github/workflows/publish-wii.yml`. The workflow `Publish Wii` signs the build and numbers it **live+1**: numbers can't be chosen or skipped. Seimy's lab builds (R47 to R50) are a separate private namespace.
  - Verify every publish: `gh run list -R seiiimy/brawl-online-wii --workflow publish-wii.yml --branch crossplay/input-session -L 1`, `gh run watch ID --exit-status`, then grep the log for `Confirmed live`.
- `main` must stay merged from the live branch, with a normal merge and never a force push. Pushing `main` never publishes.
- Git and GitHub only as Hero88go: `GH_TOKEN=$(gh auth token -u Hero88go)`, git through a credential helper that echoes that token. The default credential gets "Repository not found". Never use the personal account.
- **Messages to Seimy are in English** (owner rule). Send through Walter: `py -3.12 <scratchpad>/dm_file.py 1265066153341096028 msg.txt [files]` (channel 1573291551046766622). Her brother is 670467393696432138. Never interrupt or talk over Seimy or the owner.
- Commits end with the project's co-author line. Never push secrets, `.env`, raw logs, Seimy's drive images or the SDK.
- Never call something fixed until it has run on Seimy's Wii. Keep "lab pass" and "hardware pass" separate in every message.

## 3. Boot path (USB-only), with addresses

1. **HBC app** `apps/brawl-wii-check/boot.dol`: source in `console/`, built by `console/build.sh` under WSL devkitPPC (`~/bosdk`). `meta.xml` needs `<ahb_access/>`. Start runs `apps/brawl-wii-check/loader.dol` with argv `RSBE01 -codespath=usb:/Project+`.
2. **loader.dol** is Seimy's integrated USB loader (USB Loader GX based, hash `3f14eb50...`). `console/start.h` patches it in memory before jumping: blob `usb-only/handoff/handoff.c` at `0x80CF9D2C`, entry offset in `console/usb_handoff.h`. The loader:
   - reloads into d2x cIOS 249 (Seimy: base 56, r65535);
   - finds the WBFS game, sends the DI `0xF9` frag list, loads the apploader and applies the GCT;
   - **leaves its UMS fd open and writes `"USB2"` (0x55534232) to `0x80002FF0` and the fd to `0x80002FF4`**.
   - v33 fix: libogc `USB_Deinitialize` (0x80C87AC8) closed stale host fds equal to the live UMS fd. handoff.c sets those to -1.
3. **Brawl + Project+ codes** `Project+/RSBE01.GCT`: Project+ 3.2.1's 102104-byte code prefix plus our **USB driver tail** (`usb-only/usbdrv/`: `usbdrv.c`, `link.ld`, `stub.s`, `build.sh` → `usbfs_codes.bin`).
   - The C0 stub copies blob A to `0x803EE1A0` and blob B to `0x803EE9A0`, over the dead SD driver.
   - It swaps PrFILE2's 8 driver function pointers at `0x8041F3B8`, so Project+'s "SD" reads (`/Project+/pf/...`) go to UMS on the handed fd.
4. **Driver behaviour today (v40):**
   - Takes the fd from `0x80002FF0` and checks capacity (`UMS 0x554D5302`).
   - Finds the first FAT32 partition in the MBR and exposes that volume: every sector gets the offset, and hidden sectors read as 0.
   - Reads use `IOS_Ioctlv(fd, 0x554D5303, 2, 1, vec)` with a 32-byte-aligned MEM2 bounce buffer, **8 sectors (4 KiB) per call**, and up to 32 tries 5 ms apart.
   - Writes are acknowledged and dropped. The game never writes the USB.
   - On failure it calls Brawl's `OSFatal` (0x801DB7E8, white on red): `BO USB read error|capacity|no USB from loader`.
   - Slot LED (`0xCD0000C0` bit 0x20): 3 blinks at mount, and on only while a read is inside IOS.
5. **The app** (`console/game.h`: `upgradeUsbGct`, `restoreUsbGct`; `console/usb_gct.h`, `usb_gct_prefix.h`) rewrites any non-shipped `RSBE01.GCT` on USB-only setups to the exact shipped one. The replaced file is kept as `RSBE01.lab`. **When you change the driver:**
   - update `usbGctTail` and `usbGctSha`;
   - add the previous hash to the upgrade list (current list: `3e66dcbd`, `68803b76`, `f61e336a`, `d0debe3a`, `61e8f0bd`, `6a236720`; v40 is `d48782e2`).

**HARD LIMIT:** Project+'s code area ends at `0x80580000` (loader log: "Ocarina codes applied to 0x80566528 size 105176"). The GCT must stay at or under **105176 bytes**. Over that, the driver silently never loads, Brawl falls back to the disc's common2.pac, and you get the `800264EC` crash. v40 is 105128 bytes (48 to spare). `bash build.sh` prints the tail size. The GCT size is 102104 + tail.

## 4. What each version did on Seimy's Wii

| Build | Hardware result | What we learned |
|---|---|---|
| v33 | "An error has occurred" (fixed) | libogc deinit closed the UMS fd, and DI reused fd 4 |
| v34/v35 | Crash SRR0 `800264EC` DAR `0x20` | Project+ couldn't read common2.pac in game; the disc copy loaded and Syriinge never ran |
| Seimy V45 | **Green: in-game read of common2.pac header 1040e169 00415243 correct** | Volume-direct reads **do** work on her Wii, at least for the first reads |
| Seimy W46 | Stopped on a game-side write request (intentional halt) | PrFILE2 writes last-access dates: 72 writes per lab boot |
| v36 | Endless black screen, no exception | Partition fix removed the crash |
| v37 | Black | Writes dropped; not the cause, or not the only cause |
| v38 | Black, **no red screen** after 2+ minutes | No read failed 32 times. The hang is a call that never returns |
| v39 | Seimy answered **"A": slot light solid, never off** | A UMS_READ entered d2x and never returned. Caveat: her reply came about 60 s after v39 went live, so it may describe an older build |
| v40 | **No result yet** (live 2026-12-19 04:44 UTC; Seimy only said "thanks") | 4 KiB reads + 3 mount blinks |
| Seimy R49 | Black on hardware | Her own driver and loader variant (64 FAT mount pages) |
| Seimy R50 | Reaches the Online menu twice in Hero's Dolphin; **never run on hardware** | `lab/seimy-r50-usb-boot` @ `2b456de`, standalone HBC zip, trace and tests |

Seimy's full review: `HERO-USB-PPLUS-24H-2026-12-19.md` (the owner has it; her R50 README is on her branch). Earlier handoff: `HERO-HANDOFF-V37-2026-12-18.md` (repo root, sections 0 to 6).

## 5. The blocker, precisely

On the real Wii, a game-side `UMS_READ_SECTORS` ioctlv to d2x 249 **does not return**. At the same time, d2x's DI plugin is streaming Brawl from the same drive.

d2x source (`ehcmodule` / `usbstorage.c`, local copies `C:\BrawlLab\d2x_tiny_ums.c`, `C:\BrawlLab\d2x_usbstorage.c`): `USBStorage_Read_Sectors` loops forever on a failing transfer (`if(retry>12) retry=12; // infinite loop`), and `unplug_device` keeps it spinning. So any transfer the drive or controller can't complete becomes a permanent hang inside IOS. Our retry loop and OSFatal never get control back.

Emulators never fail or block a host-image read, which is why Dolphin always passes.

What is **ruled out** (each lab-tested, all pass with standard bytes): hidden-sectors value, an `EB 58 90` MBR, an empty SD inserted, d2x 249/250/251 variants, a second IOS reload, cache coherency (Brawl's `IOS_Ioctlv` 0x80213090 → 0x80212E70 flushes every vector), and the loader sending `UMS_UMOUNT` (it only sends INIT/CAP/READ/WRITE).

**Leading hypotheses** (none proven; test them on hardware in this order):
1. **Concurrency in d2x between the DI WBFS stream and game UMS reads on one EHCI device.** The DI plugin reads the drive from inside IOS, and our ioctlv comes from PPC on another fd. A clash on the bulk endpoints or the CBW tag can produce exactly a transfer that never completes. Test: a build that makes **no** DI disc reads while a UMS read runs. Or the reverse: a build that reads every Project+ file it needs **before** the game starts streaming (see 6.2).
2. **Buffer placement or size the EHCI module dislikes:** MEM2 address range, a bounce inside a game heap that IOS can't DMA to safely, length versus the 4096-byte `MAX_TRANSFER_SIZE`. Seimy's MEM2 note: `usb-only/lab/HERO-V38-MEM2.md` @ `befbbea`.
3. **Calls from the wrong context:** a PrFILE2 driver call made with interrupts off or from a callback, blocking on IPC. Check where `drv_read` is called from (thread versus callback) on the first and on the hanging read.
4. **Her specific drive:** USB Loader GX streams from it fine, but first-sector reads after the DI frag setup may need `UMS_INIT` again or a start-unit. Compare to how USB Loader GX's own in-game file access works (it has none: it uses SD or NAND emulation).

## 6. Paths to a fix, best first

1. **Get the exact hang point on hardware with one build.** Make one LAB build (never public) with **separate LED patterns or OSFatal checkpoints**:
   - after loader cleanup;
   - at `drv_init`;
   - after the marker check;
   - after capacity returns;
   - after the MEM2 allocation;
   - before and after the **first** read, then the Nth read (count reads into a RAM word and show it with OSFatal on a timer or on a button combo).
   
   Seimy runs it once with a phone video. That answers "first read hangs" versus "read N hangs while DI is streaming".
2. **Avoid concurrent UMS during gameplay (most robust, still 1:1).** Project+ reads only `pf/` files. Prefetch the files PrFILE2 asks for into MEM2 while the disc is idle. Or, simpler and fully 1:1 with the working setup: have the **app copy the needed `Project+` tree to a RAM-backed or NAND-emulated location**. Option to evaluate: d2x includes FAT, FFS and NAND-emulation modules. USB Loader GX's NAND emulation on USB could serve `sd:`-style reads without game-side UMS calls.
3. **If the first read itself hangs:** re-send `UMS_INIT` on the handed fd before the first read, or open `/dev/usb2` freshly while still in the loader and hand that fd over. Compare against Seimy's V45, which **did** read on hardware: diff its driver against v40 byte for byte. Check the bounce buffer address, vector layout, sector count and call context. Whatever V45 did differently is the strongest lead in the project.
4. Only after hardware reaches the Project+ menu: test the Online menu, then a Direct match and a rematch with isolated accounts. Then run the SD regression and the USB plus disc regression.

## 7. Lab (it can only prove "doesn't break")

- **Dolphin with USB mass storage and d2x DI emulation:** `C:\BrawlLab\usbonly\dolphin` (patch also at `usb-only/lab/dolphin-usb-wbfs-lab.patch`).
- **Runners** (copies are in `usb-only/lab/`):
  - `C:\BrawlLab\start23\streamrun.sh NAME` with `IMG=`, `NAND=/c/BrawlLab/usbonly/nand_modmii`, `DOLSRC=<boot.dol>`, `NOBUILD=1`, `SECS=`;
  - `usbrun.sh` (USB plus disc);
  - `run.sh NAME SECS` (SD).
- **Images:** `C:\BrawlLab\start23\usbstream.raw` (standard), `seimy.raw` (her layout: partition LBA 36224, 241791616 sectors, sparse). Rebuild with `usb-only/lab/mk_seimy_layout.py`, which uses SetEndOfFile. Never use `f.truncate()`: it zero-fills and filled C: twice. C: is nearly full (about 5 GB free), so check `df -h /c` first.
- **Pass check in the log** `C:\BrawlLab\usbonly\test\NAME\user\Logs\dolphin.log`:
  - `File Read (SD): /Project+/pf/system/common2.pac` from the Project+ path (`at 3` means through the driver);
  - `[BO-Wii] CSE scene guard active` (the plugin loaded);
  - `grep -c "UMS write"` = 0.
- **Lab app build:** `CHECK_BUILD='NN -DSTART_TEST=1' bash console/build.sh` under WSL. Host tests: `source /mnt/c/BrawlLab/usbonly/ci_tests.sh` plus `python3 console/run_start_media.py`.
- Lab limits: emulated reads never fail or block, and there's no real EHCI and no IOS thread timing. **Use the lab only for regression.**
- **Hand-delivering a lab build:** Seimy's `BrawlOnlineForWii-Repair.exe` (release `wii-repair-v34`, `companion/wii_repair.py`) sends a DOL by Wiiload to HBC. Keep test builds in a separate app folder (for example `apps/bo-ramtest-NN`) so they never replace the public app. The public app reinstalls itself over lab builds that carry other build tags.

## 8. Current state of the code

- Live: **v40** `86b172d` on `crossplay/input-session` (release `wii-321-g4-c40`); `main` is merged and identical.
- Seimy's R50 lab: `lab/seimy-r50-usb-boot` @ `2b456de` (not merged, not public).
- Working tree: `C:\Users\Chandler\NEW project\bo-check22` (branch `fix/usb-partition`).
- Key files: `usb-only/usbdrv/usbdrv.c`, `usb-only/handoff/handoff.c`, `console/start.h`, `console/game.h`, `console/usb_gct.h`.

## 9. Definition of done

On Seimy's Wii, USB only (no SD, no disc), cold boot, then open Brawl Online for Wii and press Play:
1. the Project+ title and menus appear;
2. the Brawl Online Online menu works;
3. a Direct match and a rematch against a PC player complete.

After that, the SD setup and the USB plus disc setup must still pass, and the result must be published as a normal live+1 release. Report each step as hardware-proven or not.
