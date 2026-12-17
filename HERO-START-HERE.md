# Seimy → Hero88go · Brawl Online for Wii v26 / Game 4 · LIVE

**15 Dec 2026 20:39 – 16 Dec 2026 20:39, Lima (UTC−5)**

[Release v26](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c26) · [Production commit](https://github.com/seiiimy/brawl-online-wii/commit/0ae36ee745724478e09b4de1cf6a39504f0f90ce) · [Publish Wii](https://github.com/seiiimy/brawl-online-wii/actions/runs/49952245709) · [Source diff from Hero v25](https://github.com/seiiimy/brawl-online-wii/compare/c5db643...0ae36ee)

Hero, continue from `crossplay/input-session` after fetching current changes. Read [AGENTS.md](https://github.com/seiiimy/brawl-online-wii/blob/0ae36ee745724478e09b4de1cf6a39504f0f90ce/AGENTS.md). Your one-app Start is live with Seimy’s media checks. No merge or second publication is needed. The lab branch contains earlier experiments. Do not merge it or distribute its binaries.

Keep Hero’s one-press Start and the current Brawl Online for Wii branding, art, layout, controller hints, update flow and install paths. Seimy wants the original Project+ functions available within one app. The earlier proposed name was “Brawl Online Wii”. Advanced controls should remain accessible without adding a second Play screen.

The historical Check 22 patches and offline DOL are evidence only. Do not apply or ship them. The older ELF transfer opens another menu and would undo Hero’s direct launch. We also left out the old boot.elf requirement, lab-only offline switches and paired launcher checks that could reject a valid standalone installation. The production diff contains only console/start.h, console/main.cpp and console/run_start_media.py. No WAD, USB installer, gameplay or publisher changes.

## Timeline and evidence (Lima)

| When | Work and result |
|---|---|
| Dec 15 21:30–21:33 | [PR 9](https://github.com/seiiimy/brawl-online-wii/pull/9) merged as cdd8be2. Check 22 selects USB when the inserted SD lacks the checker folder. [Publish Wii 13](https://github.com/seiiimy/brawl-online-wii/actions/runs/49702200169) passed. [Check 22 report](https://github.com/seiiimy/brawl-online-wii/blob/0ae36ee745724478e09b4de1cf6a39504f0f90ce/HERO-HANDOFF-CHECK22-2026-12-15.md) records modified Dolphin upgrades from local 21 with blank SD and stock 21 without SD. Reopening 22 with blank SD produced zero USB writes. Game 4 stayed unchanged. This tested the updater, not a full USB game boot. |
| Dec 16 15:22–15:56 | Seimy lab built the [interface plan](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Plan-Brawl-Online.html), [Phase 1 menu and file checks](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-Phase1.md), then [Phase 2](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Hero-Phase2.md) with the pinned SDK. Prior host, recovery, load-method, self-update and simulated PowerPC argument tests passed per the lab notes. In isolated Dolphin 2609b, trial 9b361f6, a short A press reached the stock launcher menu on synthetic SD. No game in that test. Frames [1](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-LAB-1.png), [58](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-LAB-58.png), [340](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-LAB-340.png). |
| Dec 16 18:10 | Hero [v23](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c23) added direct Start with loader.dol, game source and codespath selection, Homebrew label migration and removal of separate test entries from the normal flow. Hero reports SD + disc in Dolphin reached Syringe and PPOnline. |
| 18:33 | Hero [v24](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c24) added a GCT and common2.pac presence/size check. Missing PAC stopped Start in Dolphin. Hero linked the crash reported on two Wiis (SRR0 0x800264ec, DAR 0x20) to Project+ failing to load its PAC. This does not establish why the drive failed on Seimy’s Wii. |
| 18:43 | Hero [v25](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c25) c5db643 accepts apps/brawl-wii-check/loader.dol with Project+ on that drive and retains legacy launcher lookup. Hero reports Dolphin loaded the online plugin with SD + disc and no apps/project+ folder. [Publish Wii 16](https://github.com/seiiimy/brawl-online-wii/actions/runs/49934432262) passed. Service checked at v25 / Game 4. |
| 20:23–20:30 | [Archive 7b06e6c](https://github.com/seiiimy/brawl-online-wii/commit/7b06e6c123565cf1c697e72e11c540f27b092d0d) added 12 reference files on a separate branch. This follow-up ports the useful Phase 1/2 read checks onto Hero’s v25. |
| 20:33–20:37 | [Isolated lab build](https://github.com/seiiimy/brawl-online-wii/actions/runs/49951638714) passed the new host regression on Linux and built with Hero’s verified build-tools-1. Two offline Dolphin profiles exercised the media checks. |
| 20:38 | The clean production commit 0ae36ee went live as v26. Publish Wii ran updater, recovery, worker, UI, repair, load-method and media tests, built, signed and compared the live delivery. The release tag resolves to the same commit. Both service endpoints independently returned the expected versions and digests. |

## What changed and what passed

The resolver probes one byte of loader.dol, the selected regional GCT and pf/system/common2.pac using the local mount that corresponds to the launch arguments. An unreadable candidate can fall through to a working second volume. If none succeeds, the first read error takes precedence over generic SD advice. Start repeats the probes before any transfer or IOS shutdown and preserves the specific error in the UI. The actual loader read, arguments and IOS reload sequence remain Hero’s.

Run `python3 console/run_start_media.py` with a C++17 compiler. **Passed on Windows with Python 3.12.11 and Zig 0.13.0 C++**. The [test](https://github.com/seiiimy/brawl-online-wii/blob/0ae36ee745724478e09b4de1cf6a39504f0f90ce/console/run_start_media.py) compiles the actual resolver and beginning of boot with simulated mounts and stops before the loader transfer. Covers SD + disc, USB with absent/blank SD, legacy meta.xml and remapped paths, fallback, missing/tiny PAC, missing game media, failed open, immediate EOF and access lost after selection. No physical device is needed.


## Dolphin evidence for v26

Windows Dolphin, direct boot with START_TEST, dummy channel, offline profiles, no account or pairing data. Two isolated 128 MiB FAT32 images at Load/WiiSD.raw. Original Wii Lite 3.2.1 loader in apps/brawl-wii-check plus RSBE01.GCT. No separate launcher. The initial Wii/sd.raw location did not supply the expected logs. The final runs used the correct path and read start-test.txt after Dolphin closed.

- missing4, PAC absent → Project+ pf/system/common2.pac missing. Launch arguments stayed empty.
- complete4, PAC present → selected sd:/apps/brawl-wii-check/loader.dol and -codespath=sd:/Project+. Requested USB Brawl or disc, as expected.
- Both fixtures omitted the game, full menu files and signed plugin. Both logged verified=0. These runs confirm preflight only. No gameplay, post-IOS USB read, second probe on real hardware or signed v26 upgrade was demonstrated. The lab artifact differs from the release DOL. Host tests simulated read failure at launch.
- Compiler warnings included potential clipping of very long custom codespath arguments in the host harness, an unused helper and an mbedTLS unused variable. Check long custom paths separately.

## Delivery evidence · SHA-256

- Signed release payload boot.dol, status version 26 · bb4a7d0ca86270bc4d2d6fbe02539910b75f03aff76c334d419780aef90cdaa6
- PPOnline.rel, game-status version 4 · 2e19b4a5508d24a12802bdb386f69f00bbf5a869d23e64e7c8e2f198304ef572
- checker.bwc · b6f749bfc7bb532391165b025c6460b96b4a28aa9ce87fe9dbd4e9dfb7f83288
- game.bwg · cbabd1853d1354447c2132cdbe39c7564c8025d644331d9d4e41c8d9fe942b1e
- Offline test DOL only · c8d887097a2f0ea451c41cc43aa1cb3a4178f01bcc35ef9460e134313dfed35f

## Next steps for Hero

1. On disposable media verify v25 → v26, exit and reopen, then test from Check 22. Confirm loader installation and the first failed Start message, retry, tap and held A with both controllers. Validate long custom paths. An updater alone does not prove the correct Project+ loader is installed.
2. In modified Dolphin with isolated accounts and disposable images, compare stock v25 and signed v26. Test SD + disc without apps/project+, legacy installation, clean install and upgrade from 22. Verify which loader and GCT each package installs. Check the empty-SD upgrade case separately from launch.
3. Reproduce WBFS and Project+ on the same USB, first without SD and then with a blank SD. Record loader hash, physical mount, codespath, game source, IOS before and after reload, cIOS 249 if reached, USB reinitialization and the actual in-game PAC read. Confirm title, plugin, Direct match, rematch, exit and reopen. Repeat on a real Wii before marking USB solved. Preserve Seimy’s media.
4. Compare original settings, add-ons, source selection and recovery with v26. Keep the original visual identity. Animated channel and Unranked automation remain separate follow-ups. Never merge the archived binaries into production.

[Original product brief](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/HERO-BRAWL-ONLINE-WII.md) · [Full historical diff](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-Check22-to-Phase2.patch) · [Phase 1](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-Phase1.patch) · [Incremental Phase 2](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Play-Phase2-only.patch) · [Offline historical build](https://github.com/seiiimy/brawl-online-wii/blob/c31f3f54580e82bf724c188c7f6f0837f9b3d5ed/lab/play/Brawl-Play-LAB-Phase2.zip)

