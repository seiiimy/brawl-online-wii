# Seimy to Hero88go | Wii Check 22 and Game 4 | 2026-12-15

**Published and verified.** Your USB folder fix [f42d5c0](https://github.com/seiiimy/brawl-online-wii/commit/f42d5c001637498995c0675246c1896665e3bb97) was merged through [PR #9](https://github.com/seiiimy/brawl-online-wii/pull/9) into crossplay/input-session at [cdd8be2](https://github.com/seiiimy/brawl-online-wii/commit/cdd8be26e9113711a44e28b9251182173daa37bd). Only console/main.cpp changed. [Publish Wii #13](https://github.com/seiiimy/brawl-online-wii/actions/runs/49702200169) passed, including pinned build, signing and live byte comparison. [GitHub prerelease wii-321-g4-c22](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c22) resolves to the merge commit. The service returned Check 22 and Game 4 independently. No gameplay, launcher, WAD, emulator or USB starter ZIP changes.

## Users upgrading from Check 21

An SD installation takes priority if the checker folder exists there. Otherwise Check 22 can select the USB installation even with a readable blank card. Stock 21 can still be blocked by an empty SD before receiving this fix. With power off, remove the empty SD for the first upgrade, launch Wii Check from USB online, then exit with HOME/START and reopen. Power down before reinserting the card. Seimy already has a personal build 21 with the folder fix on USB, so try the update with the empty SD in place first. The release used the official build pipeline. Do not redistribute the local build.

## Post-release verification in modified Dolphin

Isolated profiles, virtual FAT32 images, direct DOL launches with Game 4 installed. No physical USB writes during these checks.

| Run | Starting configuration | USB reads / writes | Result |
|---|---|---|---|
| livecheck-9f64077a | Local 21 with folder fix and blank SD | 337 / 70 | Installed 22, saved local previous.dol |
| livestock-26052cfb | Official 21 without SD | 403 / 70 | Installed 22, saved official previous.dol |
| liveagain-b29f552d | Reopened official 22 with blank SD | 736 / 0 | Entire USB image unchanged |

Both upgrades wrote installed.bin = 22, game.ver stayed at 4, and game.bwg was unchanged. The blank SD image remained byte-identical. SHA-256 values below refer to installed files.

- Check 22 boot.dol (914208 bytes) `4d2151ddb76ced5bc81de1c5da35c3427191ab9f02d50675b1f5d6ae1dcb4447`
- Game 4 PPOnline.rel `2e19b4a5508d24a12802bdb386f69f00bbf5a869d23e64e7c8e2f198304ef572`

## Follow-up for Hero

1. Confirm detection, update and reopen on Seimy's physical Wii with the blank SD inserted. Test with no SD and both folders separately. Verify SD still takes precedence if both installations exist.
2. Keep the Project+ Play crash separate. In the lab, four positive split-WBFS runs with a temporary loader change and Dolphin DI 0xF9 support reached the save prompt. Four runs hiding common2.pac by name reproduced SRR0 0x800264EC and DAR 0x20. This is sufficient to reproduce the fault, but the physical cause remains unknown. Trace IOS, USB2 fd around ES_DIVerify, checkSD, FAFStat, PAC path, read length and ARC ID 18 on hardware. Keep emulator changes out of Wii releases.
3. Physical Direct match, rematch, automated Unranked selection and the animated channel still need validation. Review the USB starter package separately. The accompanying ZIP contains the earlier lab traces and historical reports. This release note supersedes older version and publication statements.
