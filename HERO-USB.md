# Hero88go · USB-only launch review · 16 Dec 2026

Seimy saw the Wii “An error has occurred” disc screen after Start showed **Brawl from USB** on v26. The message alone does not identify the failing read. The goal is WBFS and Project+ on one USB, with or without an empty SD, while preserving SD support.

**Review branch** `review/usb-parity-v26` starts from production 0ae36ee (v26 / Game 4). Only launcher source and tests plus this note. No workflows, games, credentials, images or binaries added here. Do not merge yet.

## Changes

- Validate the integrated loader and GCT as a pair for the active SD or USB volume. The USB bundle can be checked without apps/project+/boot.dol. Keep the legacy SD meta.xml path when no integrated USB loader exists.
- Skip duplicate USB scanning when no physical SD is available. Recheck the selected image header and split sizes on A. Reject duplicate USB copies and avoid silently switching explicit USB to disc. Prefer RSBE01 for the detected US image. Keep retry available on read failure.
- [Private build and tests](https://github.com/seiiimy/brawl-online-wii/actions/runs/49956931854) passed, including the legacy-path regression after fixing selection order. Manual offline DOL SHA256 08a512a6d820638b77ec1fcc3f97b0c3c5041f5dde3e2b3e735ce3189ce9ef70. Automatic DOL a7fb900bd1ef5391f1815f7696abaa336f0e461cef56b6a177adb84ddabbdde6. Both use a dummy update channel. Never distribute these as updates.

## Evidence and next run

Stock Dolphin 2609b, virtual SD + Rev 2 disc, automated Start verified Game 4 and read common2.pac. The first synthetic FAT image loaded zero plugins. After setting the archive bit on the four REL files, Syringe loaded all four including PPOnline. This is a test image finding, not a diagnosis of Seimy’s Wii.

[USB Dolphin build](https://github.com/seiiimy/brawl-online-wii/actions/runs/49956827800) still compiling at 22:21 Lima. Based on 580a5e2494506cda3887b03735cd043a7a032003 with Hero’s USB patch and the same pinned bzip2 commit from libarchive. [Build recipe](https://github.com/seiiimy/brawl-online-wii/blob/7acc4f8120710f23d1f8735da3e79430056ebb94/.github/workflows/usb-parity-lab.yml). Original [lab source](https://github.com/seiiimy/brawl-online-wii/tree/3ab7e447a84cbb0d079ea6116bf8899663895b03).

1. Use isolated profiles and the modified Dolphin. Set DOLPHIN_STOCK_LAUNCHER=1 and DOLPHIN_USB_STORAGE_IMAGE to a disposable MBR FAT32 image. Seimy’s local parity/lab-usbgame.raw has two WBFS parts with the map and sampled sectors checked against Rev 2. No game uploaded.
2. Run USB only with no DefaultISO and no SD, repeat with blank SD, then SD + USB WBFS. Compare USB Project+ with a virtual disc separately. Log start-test.txt, IOS changes, DI commands, UMS reads, PAC and plugin loading. A disc control cannot prove WBFS streaming.
3. Confirm on real Wii before release. If the emulator stops at a missing cIOS DI operation, document that boundary. Check Direct and rematch with isolated accounts later. Keep the installed launcher until the USB-only replacement passes.
