# Seimy to Hero88go · Project+ launch from Wii Check · 16 Dec 2026

Local experiment only. No push, PR, automatic publication or physical USB writes. The packaged DOL is an offline lab build in its own Homebrew folder. Keep Check 22 and Game 4 in place.

## Result

One simulated GameCube A press on Play opened the stock Project+ menu directly from Wii Check in Dolphin 2609b with an isolated SD image. The stock menu remains interactive by design. No automatic second Play, config edit or replacement launcher. The game was not included. This does not resolve the earlier physical crash inside Brawl.

The winning run was trial-9b361f6, hidden desktop, muted, private profile, 128 MiB synthetic FAT32 SD with the original Wii Lite 3.2.1 launcher, its config, RSBE01.GCT, four core menu files and common2.pac. The DOL was booted directly in Dolphin. No DTM was loaded. A timed virtual pad expression sent a single pulse, (timer(30.0) > 0.55) & (timer(30.0) < 0.57). Frame 1 shows the launch message. Frames 58 and 340 show the Project+ menu with PLAY highlighted. The later news download warning is from Project+ itself. Earlier attempts without a mapped device did not activate Play. A sustained input with a movie attached faded out after the first launcher frame. Use a short press, and test held-button behavior before release.

## Reproduce from source

Use a clean lab branch based on [56c9af7](https://github.com/seiiimy/brawl-online-wii/commit/56c9af761345a0e2284070d729a9c23547a32d79). Apply Play-Check22-to-Phase2.patch with git apply --check, then git apply. If Phase 1 is already applied, use Play-Phase2-only.patch instead. Do not stack both. The local Git repository is a partial source snapshot.

The lab build uses the verified build-tools-1 SDK, CHECK_BUILD=22, CHECK_PLAY_LAB=1 defined before main.cpp, generated UI data, an all-zero test channel and direct.h host 127.0.0.1. The guest was an offline x86 Linux QEMU VM. The only compiler warning observed was an unused variable in mbedTLS bignum.c. The test variant uses apps/brawl-play-lab, skips online operations, pairing, reports, metadata sync and repair, and requests the same ahb_access metadata as Project+. No production channel or launcher binaries are bundled.

- Lab boot.dol SHA-256 2064276627525e275fa7667121a25736305ec7b6f00ed1ec3c4377182536d216, 893280 bytes.
- The active package must match the existing SD or USB boot.dol + GCT pins. The ELF is the same verified [Project+ Wii Lite 3.2.1](https://projectplusgame.com/download) boot.elf on both. The USB loader pin was derived from the official loader using the repository's usb-only/scripts/patch_loader.py. Confirm it matches the exact installed USB package before testing. Unknown builds stop in the UI.
- The handoff stages a fixed ELF layout, passes the physical device in argv[0] and codespath, unmounts filesystems, shuts down WPAD and video, and enters the verified launcher. The original autoBoot setting is untouched. The source also retains the regular checker path for later integration. The normal signed updater and Homebrew metadata in that mode need separate end-to-end verification.

## Tests

The menu, button handling, self-update, recovery and load-method host tests passed. Run console/run_project_entry.py with the unmodified boot.elf. To reproduce the additional CPU check, supply --stub with the 124-byte transfer routine extracted from the lab DOL at virtual address 0x80007cc0 and install Unicorn 2.1.4 in the test environment. The actual PowerPC transfer and original ELF argument parser passed independently for SD and USB. The simulation checks memory bounds, BSS and two device-specific arguments, skipping hardware initialization.

## Remaining checks

1. Run this exact lab DOL in USB-enabled Dolphin with the matched package, then on hardware with and without a blank SD. Inspect IOS, USB reinitialization, Homebrew permissions, exit behavior and memory placement. This version does not force an IOS reload before entering BML.
2. Confirm the original launcher remains accessible. Test an unknown loader and a missing PAC on disposable media. The PAC probe reads one byte before IOS changes. It cannot verify the in-game driver.
3. Compare original and integrated WBFS boot through the known crash site. Test Direct and rematch with isolated accounts. Keep autoBoot and any channel changes separate.
