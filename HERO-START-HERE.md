# Seimy → Hero88go · Brawl Online for Wii · 24-hour handoff

**15 Dec 2026 20:30 – 16 Dec 2026 20:30, Lima (UTC−5)** · [Integration branch](https://github.com/seiiimy/brawl-online-wii/tree/lab/seimy-hero-v25-integration) · **Review only.** Live baseline v25 / Game 4. Read [AGENTS.md](AGENTS.md) before development. Keep the release branch untouched until approval and isolated Dolphin tests.

## What to use

Start from this branch. The combined source is already in [console/start.h](console/start.h) and [console/main.cpp](console/main.cpp). Keep Hero’s one-press Start and the current Brawl Online for Wii branding, art, layout, controller hints, update flow and install paths. Seimy wants the original Project+ functions available within one app. The earlier proposed name was “Brawl Online Wii”. Advanced controls should remain accessible without adding a second Play screen.

The historical Check 22 patches and offline DOL are evidence only. Do not apply or ship them. The older ELF transfer opens another menu and would undo Hero’s direct launch. We also left out the old boot.elf requirement, lab-only offline switches and paired launcher checks that could reject a valid standalone installation. No new version, signing, WAD, USB bundle or gameplay change in this integration.

## Timeline and evidence (Lima)

| When | Work and result |
|---|---|
| Dec 15 21:30–21:33 | [PR 9](https://github.com/seiiimy/brawl-online-wii/pull/9) merged as cdd8be2. Check 22 selects USB when the inserted SD lacks the checker folder. [Publish Wii 13](https://github.com/seiiimy/brawl-online-wii/actions/runs/49702200169) passed. [Check 22 report](HERO-HANDOFF-CHECK22-2026-12-15.md) records modified Dolphin upgrades from local 21 with blank SD and stock 21 without SD. Reopening 22 with blank SD produced zero USB writes. Game 4 stayed unchanged. This tested the updater, not a full USB game boot. |
| Dec 16 15:22–15:56 | Seimy lab built the [interface plan](lab/play/Plan-Brawl-Online.html), [Phase 1 menu and file checks](lab/play/Play-Phase1.md), then [Phase 2](lab/play/Hero-Phase2.md) with the pinned SDK. Prior host, recovery, load-method, self-update and simulated PowerPC argument tests passed per the lab notes. In isolated Dolphin 2609b, trial 9b361f6, a short A press reached the stock launcher menu on synthetic SD. No game in that test. Frames [1](lab/play/Play-LAB-1.png), [58](lab/play/Play-LAB-58.png), [340](lab/play/Play-LAB-340.png). |
| Dec 16 18:10 | Hero [v23](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c23) added direct Start with loader.dol, game source and codespath selection, Homebrew label migration and removal of separate test entries from the normal flow. Hero reports SD + disc in Dolphin reached Syringe and PPOnline. |
| 18:33 | Hero [v24](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c24) added a GCT and common2.pac presence/size check. Missing PAC stopped Start in Dolphin. Hero linked the crash reported on two Wiis (SRR0 0x800264ec, DAR 0x20) to Project+ failing to load its PAC. This does not establish why the drive failed on Seimy’s Wii. |
| 18:43 | Hero [v25](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c25) c5db643 accepts apps/brawl-wii-check/loader.dol with Project+ on that drive and retains legacy launcher lookup. Hero reports Dolphin loaded the online plugin with SD + disc and no apps/project+ folder. [Publish Wii 16](https://github.com/seiiimy/brawl-online-wii/actions/runs/49934432262) passed. Service checked at v25 / Game 4. |
| 20:23–20:30 | [Archive 7b06e6c](https://github.com/seiiimy/brawl-online-wii/commit/7b06e6c123565cf1c697e72e11c540f27b092d0d) added 12 reference files on a separate branch. This follow-up ports the useful Phase 1/2 read checks onto Hero’s v25. |

## What changed and what passed

The resolver probes one byte of loader.dol, the selected regional GCT and pf/system/common2.pac using the local mount that corresponds to the launch arguments. An unreadable candidate can fall through to a working second volume. If none succeeds, the first read error takes precedence over generic SD advice. Start repeats the probes before any transfer or IOS shutdown and preserves the specific error in the UI. The actual loader read, arguments and IOS reload sequence remain Hero’s.

Run `python3 console/run_start_media.py` with a C++17 compiler. **Passed on Windows with Python 3.12.11 and Zig 0.13.0 C++**. The [test](console/run_start_media.py) compiles the actual resolver and beginning of boot with simulated mounts and stops before the loader transfer. Covers SD + disc, USB with absent/blank SD, legacy meta.xml and remapped paths, fallback, missing/tiny PAC, missing game media, failed open, immediate EOF and access lost after selection. No physical device is needed.

**Limit:** no integrated Wii DOL built or Dolphin/real Wii run for this revision. The read probe cannot verify the entire file, detect every media swap or guarantee access after IOS reload. Prior tests above belong to their own builds. A v25 app update alone does not prove that the appropriate loader was installed.

## Next steps for Hero

1. Review the source diff against 7b06e6c. Run the existing UI, recovery, self-update and load-method suites. Build locally with build-tools-1. Confirm failed Start leaves a readable message, navigation and retry, with both Wii and GameCube controllers. Check tap and held A.
2. In modified Dolphin with isolated accounts and disposable images, compare stock v25 and this build. Test SD + disc without apps/project+, legacy installation, clean install and upgrade from 22. Verify which loader and GCT each package installs. Check the empty-SD upgrade case separately from launch.
3. Reproduce WBFS and Project+ on the same USB, first without SD and then with a blank SD. Record loader hash, physical mount, codespath, game source, IOS before and after reload, cIOS 249 if reached, USB reinitialization and the actual in-game PAC read. Confirm title, plugin, Direct match, rematch, exit and reopen. Repeat on a real Wii before marking USB solved. Preserve Seimy’s media.
4. Compare original settings, add-ons, source selection and recovery with v25. Keep the original visual identity. Animated channel and Unranked automation remain separate follow-ups. For future review isolate only the source and test changes from the archive. Never merge the archived binaries into production.

[Original product brief](lab/play/HERO-BRAWL-ONLINE-WII.md) · [Full historical diff](lab/play/Play-Check22-to-Phase2.patch) · [Phase 1](lab/play/Play-Phase1.patch) · [Incremental Phase 2](lab/play/Play-Phase2-only.patch) · [Offline historical build](lab/play/Brawl-Play-LAB-Phase2.zip)
