# Seimy → Hero88go · 24-hour handoff · v26 / Game 4

15 Dec 2026 22:23 through 16 Dec 2026 22:23 Lima (UTC−5). Review only. Do not merge the USB experiments into production.

## Production verification after the interrupted session

**The interruption left the public v26 release and Game 4 unchanged.** Rechecked at 22:23 Lima. The local wait was interrupted. The independent [USB Dolphin job](https://github.com/seiiimy/brawl-online-wii/actions/runs/49956827800) still showed “Compile USB Dolphin” in progress at that check. Do not treat the interruption as cancellation of GitHub Actions or a completed emulator test.

- Both `crossplay/input-session` and [wii-321-g4-c26](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c26) resolve to [0ae36ee745724478e09b4de1cf6a39504f0f90ce](https://github.com/seiiimy/brawl-online-wii/commit/0ae36ee745724478e09b4de1cf6a39504f0f90ce). [Publish Wii](https://github.com/seiiimy/brawl-online-wii/actions/runs/49952245709) completed successfully before the lab session.
- Live /release/status returned version 26 with the original boot.dol SHA-256 `bb4a7d0ca86270bc4d2d6fbe02539910b75f03aff76c334d419780aef90cdaa6`. The copy in Seimy’s Documents matched.
- Live /release/game-status returned Game 4 with the original PPOnline.rel SHA-256 `2e19b4a5508d24a12802bdb386f69f00bbf5a869d23e64e7c8e2f198304ef572`.
- The physical USB was disconnected at recheck. Its v26 installation was verified earlier. No claim of a fresh physical read or successful USB-only game boot.

## Timeline

| When | Work and result |
|---|---|
| Dec 16 15:22–15:56 | Seimy lab built the [interface plan](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Plan-Brawl-Online.html), [Phase 1 menu and file checks](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-Phase1.md), then [Phase 2](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Hero-Phase2.md) with the pinned SDK. Prior host, recovery, load-method, self-update and simulated PowerPC argument tests passed per the lab notes. In isolated Dolphin 2609b, trial 9b361f6, a short A press reached the stock launcher menu on synthetic SD. No game in that test. Frames [1](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-LAB-1.png), [58](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-LAB-58.png), [340](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-LAB-340.png). |
| Dec 16 18:10 | Hero [v23](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c23) added direct Start with loader.dol, game source and codespath selection, Homebrew label migration and removal of separate test entries from the normal flow. Hero reports SD + disc in Dolphin reached Syringe and PPOnline. |
| 18:33 | Hero [v24](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c24) added a GCT and common2.pac presence/size check. Missing PAC stopped Start in Dolphin. Hero linked the crash reported on two Wiis (SRR0 0x800264ec, DAR 0x20) to Project+ failing to load its PAC. This does not establish why the drive failed on Seimy’s Wii. |
| 18:43 | Hero [v25](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c25) c5db643 accepts apps/brawl-wii-check/loader.dol with Project+ on that drive and retains legacy launcher lookup. Hero reports Dolphin loaded the online plugin with SD + disc and no apps/project+ folder. [Publish Wii 16](https://github.com/seiiimy/brawl-online-wii/actions/runs/49934432262) passed. Service checked at v25 / Game 4. |
| 20:23–20:30 | [Archive 7b06e6c](https://github.com/seiiimy/brawl-online-wii/commit/7b06e6c123565cf1c697e72e11c540f27b092d0d) added 12 reference files on a separate branch. This follow-up ports the useful Phase 1/2 read checks onto Hero’s v25. |
| 20:33–20:37 | [Isolated lab build](https://github.com/seiiimy/brawl-online-wii/actions/runs/49951638714) passed the new host regression on Linux and built with Hero’s verified build-tools-1. Two offline Dolphin profiles exercised the media checks. |
| 20:38 | The clean production commit 0ae36ee went live as v26. Publish Wii ran updater, recovery, worker, UI, repair, load-method and media tests, built, signed and compared the live delivery. The release tag resolves to the same commit. Both service endpoints independently returned the expected versions and digests. |
| 20:43–20:47 | Upgraded Check 22 through the official updater in isolated Dolphin. Installed verified v26 and the USB loader on JUEGOS WII. Verified the existing Game 4 receipt, GCT, PAC and four core menu files. Retained apps/project+/boot.dol because production v26 still requires it for USB validation. |
| 20:58–21:04 | Real Wii showed the disc error after “Brawl from USB”. Prepared an optional SD control using stock Project+ 3.2.1 and USB game selection. Downloaded and verified Game 4 in a virtual SD. USB-only remains the goal. |
| 21:04–21:20 | Built both private DOL variants, corrected a regression involving legacy SD meta.xml, and prepared isolated FAT32 fixtures with and without SD. Stock Dolphin control results below. |
| 22:21–22:23 | Interrupted local monitoring. Created [review snapshot](https://github.com/seiiimy/brawl-online-wii/commit/9aa58c76ad465ff1ad258eb3726ad3740d564af8) with six source/test files identical to the private lab plus this handoff. Excluded the lab workflow, binaries and images. No publish workflow ran on the review snapshot. Rechecked production above. |

## USB work still under review

Seimy saw the Wii “An error has occurred” disc screen after Start showed **Brawl from USB** on v26. The message alone does not identify the failing read. The goal is WBFS and Project+ on one USB, with or without an empty SD, while preserving SD support.

**Review branch** `review/usb-parity-v26` starts from production 0ae36ee (v26 / Game 4). Only launcher source and tests plus this note. No workflows, games, credentials, images or binaries added here. Do not merge yet.

## Changes

- Validate the integrated loader and GCT as a pair for the active SD or USB volume. The USB bundle can be checked without apps/project+/boot.dol. Keep the legacy SD meta.xml path when no integrated USB loader exists.
- Skip duplicate USB scanning when no physical SD is available. Recheck the selected image header and split sizes on A. Reject duplicate USB copies and avoid silently switching explicit USB to disc. Prefer RSBE01 for the detected US image. Keep retry available on read failure.
- [Private build and tests](https://github.com/seiiimy/brawl-online-wii/actions/runs/49956931854) passed, including the legacy-path regression after fixing selection order. Manual offline DOL SHA256 08a512a6d820638b77ec1fcc3f97b0c3c5041f5dde3e2b3e735ce3189ce9ef70. Automatic DOL a7fb900bd1ef5391f1815f7696abaa336f0e461cef56b6a177adb84ddabbdde6. Both use a dummy update channel. Never distribute these as updates.

## Evidence and next run

Stock Dolphin 2609b, virtual SD + Rev 2 disc, automated Start verified Game 4 and read common2.pac. The first synthetic FAT image loaded zero plugins. After setting the archive bit on the four REL files, Syringe loaded all four including PPOnline. This is a test image finding, not a diagnosis of Seimy’s Wii.

[USB Dolphin build](https://github.com/seiiimy/brawl-online-wii/actions/runs/49956827800) still compiling at 22:23 Lima. Based on 580a5e2494506cda3887b03735cd043a7a032003 with Hero’s USB patch and the same pinned bzip2 commit from libarchive. [Build recipe](https://github.com/seiiimy/brawl-online-wii/blob/7acc4f8120710f23d1f8735da3e79430056ebb94/.github/workflows/usb-parity-lab.yml). Original [lab source](https://github.com/seiiimy/brawl-online-wii/tree/3ab7e447a84cbb0d079ea6116bf8899663895b03).

1. Use isolated profiles and the modified Dolphin. Set DOLPHIN_STOCK_LAUNCHER=1 and DOLPHIN_USB_STORAGE_IMAGE to a disposable MBR FAT32 image. Seimy’s local parity/lab-usbgame.raw has two WBFS parts with the map and sampled sectors checked against Rev 2. No game uploaded.
2. Run USB only with no DefaultISO and no SD, repeat with blank SD, then SD + USB WBFS. Compare USB Project+ with a virtual disc separately. Log start-test.txt, IOS changes, DI commands, UMS reads, PAC and plugin loading. A disc control cannot prove WBFS streaming.
3. Confirm on real Wii before release. If the emulator stops at a missing cIOS DI operation, document that boundary. Check Direct and rematch with isolated accounts later. Keep the installed launcher until the USB-only replacement passes.
