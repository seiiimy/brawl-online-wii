# Wii v35 / Game 4 • Hero and Seimy • USB-only Project+ handoff

**18 December 2026, 22:24 UTC** • Window begins 17 December at 22:24 UTC. GitHub times are UTC. Hardware tests below are in test order. The Wii clock was not used to establish UTC.

**Live distribution confirmed 22:23:29 UTC.** [Wii v35 / Game 4](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c35) • [Publish Wii 50400949618](https://github.com/seiiimy/brawl-online-wii/actions/runs/50400949618) • [merged source eb15c58](https://github.com/seiiimy/brawl-online-wii/commit/eb15c584507780995f20b1de11c85bb025a25c26). GitHub marked PR #10 merged. All 12 changed console files matched the passing test build inputs. The production workflow signed, published and compared the live bytes. No SD/USB hardware success is inferred from release status.

- Signed app SHA-256 `b72d77b787cbbcc4852f3993a5bbb43c0bdab031ddc2416d48fb92ba3df75fb6`
- Game 4 SHA-256 `cbabd1853d1354447c2132cdbe39c7564c8025d644331d9d4e41c8d9fe942b1e` unchanged from Check 34
- Update through Brawl Online for Wii, reopen after an update if prompted. The standalone R47 test does not take this signed update.

**Start here.** On Seimy’s physical Wii without SD, C39 and H41 booted vanilla Brawl. V45 reached a matching eight-byte common2.pac header after changing the driver to expose the FAT32 volume directly. W46 reached a write request. P45 and the reported second v46 test still went black. No physical R47 result or complete USB-only Project+ menu has been confirmed for Seimy. Check the first write caller and native filesystem return path before changing IOS again.

[Integration branch](https://github.com/seiiimy/brawl-online-wii/tree/review/hero-v34-seimy-r47-usb) · [Hero’s signed Check 34 / Game 4](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g4-c34) · [Successful publish and live comparison](https://github.com/seiiimy/brawl-online-wii/actions/runs/50379109602)

## What is integrated

The v35 release combines Hero’s public v34 with Seimy’s selector through v38 LAB, descended from v33. It retains the signed build tag and same-version repair, integrated loader check, GameCube filtering, independent image and mod choices, USB Homebrew discovery, navigation and diagnostics. The identical media.h fix is present once. Guard checks use bundled() to respect the integrated loader. Hero’s update screen test now drives the new menu, including repair, cancel and report paths. The lab-only GitHub Actions workflow is excluded. No release inputs under gameplay or signing workflow changes.

R47 is a separate experimental driver reproduction under [usb-only/lab-r47](usb-only/lab-r47). It is deliberately isolated from automatic delivery. The integrated launcher does not silently install it. Check 34 and lab 34 are different builds. R47 is a standalone Homebrew test, not a public update number. The signed publisher assigns status()+1. Public v34 is the baseline. The live comparison above confirms v35.

### v35 integration on 18 December, 22:10–22:24 UTC

- [PR #10](https://github.com/seiiimy/brawl-online-wii/pull/10) brings both source histories together. Hero's integrated-loader check and Seimy's bundled() use the same loader path. The active USB mount skips legacy SD recovery. The missing-drive screen now mentions USB and SD.
- Fixed two integration issues before distribution. The old host UI test extracted a removed enum and expected the old button order. It now reads navigation.h, tests both controller paths, and covers mixed cancellation and source saving. Moved selector includes beyond the updater transaction so its isolated build remains warning-clean under -Werror.
- [Pinned SDK build and tests](https://github.com/seiiimy/brawl-online-wii/actions/runs/50400735405) passed. The lab compiled with CHECK_BUILD=35 and an inert test channel. It checked the embedded BOWII-BUILD-TAG:35; marker and the DOL hash. Separate tests exercise a v34 folder, missing or split tags, newer lab tags, truncation and the repair request floor. Production signing and the live byte comparison run separately.
- Game 4, release workflow and SDK pin are unchanged. No drive-specific LBA patch or temporary R47 writes are enabled by the public launcher. Test the source selector on hardware before drawing conclusions about USB parity.

## Shared branch during the window

| UTC | Commit | Change |
|---|---|---|
| 01:06 | [bda56be](https://github.com/seiiimy/brawl-online-wii/commit/bda56bef1dc0b5d33e3ead1a92b166869623ff02) | v30 restored USB descriptor handoff and self-restart after updates. |
| 01:14 | [eba9556](https://github.com/seiiimy/brawl-online-wii/commit/eba9556a1409fde1981e7821ad29664061c9f981) | v31 handles positive d2x sector failures and retries reads. Installs the corrected GCT. |
| 01:20 | [22d904d](https://github.com/seiiimy/brawl-online-wii/commit/22d904d4ff94d38144ddb85926a0d352a0406ba1) | v32 ships only the GCT tail, verifies the reconstructed file and resets the timeout on progress. |
| 01:24 | [f41a3d9](https://github.com/seiiimy/brawl-online-wii/commit/f41a3d9502000e35a1997f0c169c85d41f5bd37a) | Windows USB-only setup combines Project+ Lite, USB GCT and launcher on the game drive. |
| 06:10 | [cb30497](https://github.com/seiiimy/brawl-online-wii/commit/cb30497b1a4e3b56a8eb69eda6274e65b1dab58c) | v33 protects the live storage descriptor from stale IOS58 USB host shutdown after IOS249 reload. Hero reports plugin loading in patched Dolphin. |
| 20:09 | [acf1378](https://github.com/seiiimy/brawl-online-wii/commit/acf1378efa09aacf3dc9630696e2704d8884be22) | v34 filters GameCube ISOs, suppresses false SD launcher warnings and repairs mismatched lab builds using the signed release. Hero reports USB, disc and SD plugin checks in lab Dolphin. |

## Seimy’s GitHub lab during the window

| UTC | Commit | Change |
|---|---|---|
| 10:31 | [97d5406](https://github.com/seiiimy/brawl-online-wii/commit/97d54068f5fd48e68bd7f23b1f59e6ea2d20360f) | Lab 33 saved boot mode, USB apps and GameCube scan handling. |
| 10:32 | [273c0e5](https://github.com/seiiimy/brawl-online-wii/commit/273c0e547cb0a841d5fa3e6c50702b28305df431) | Added saved choice, failed write and Homebrew tests. |
| 10:36 | [a6a7663](https://github.com/seiiimy/brawl-online-wii/commit/a6a7663c539f03cf6a7564ec23fdda7b8b87ae6e) | Lab 34 identified manual test artifacts. |
| 17:15 | [6a17543](https://github.com/seiiimy/brawl-online-wii/commit/6a17543f2110a508ff7d14ccacd47929c91bf230) | Lab 35 separated image and Project+ source selection and verified loader arguments. |
| 17:19 | [6615169](https://github.com/seiiimy/brawl-online-wii/commit/6615169024f9adeab5be377603f67eb98176c93f) | Lab 36 simplified Play, Sources and Options. |
| 17:20 | [1a5e343](https://github.com/seiiimy/brawl-online-wii/commit/1a5e343cd894ddaaebc442180c118b9d113f5652) | Lab 36 corrected contextual help. |
| 17:28 | [040f1e8](https://github.com/seiiimy/brawl-online-wii/commit/040f1e8e2920269dbcd92cdb298bddeb9f37897f) | Lab 37 added Play tracing and loader diagnostics. |
| 17:36 | [ce48a9d](https://github.com/seiiimy/brawl-online-wii/commit/ce48a9d8a20ca7dcac5c410639b2fc0463bfc6cb) | Lab 38 requested IOS249 before mounting and routed diagnostics to USB. |

## Physical tests and local changes

| Test | Change and evidence |
|---|---|
| v33–34 | Initial screen showed USB US and verified loader alongside incomplete scan and an SD warning. GameCube images explained a scan false positive. Source discovery and Game 4 verification did not establish launch success. |
| v35–36 | Independent sources and simpler UI. USB/USB led to black screen. |
| v37 | Integrated A reportedly reached 08, direct B went black. File trace stopped at 02. Screen and disk checkpoints differ. |
| v38 | A and B black. Under IOS249 base 56 rev 65535, FAT32 start 36224, fraglist size 60, RSBE01 readback, disc open, reload block and apploader initialization succeeded. Device shutdown ends logging before game-side access. |
| C39 / D39 | C39 used no codes and booted vanilla. D39 tested an extra terminating NUL for the gc.txt parser. User could not identify D39, so no reliable hardware result. |
| P40 | Isolated the P+ test from C39. P40 black. The trailing NUL protected an adjacent byte in parser simulation. |
| H41 / P41 | H41 used the hook and a padded immediate GCT terminator. Vanilla booted. P41 separated transfer arguments onto distinct cache lines with the full mod and failed. |
| E42 / S42 | Preinstalled driver and eight function pointers through gc.txt. S42 additionally limited transfers to one sector. Both black without SD. |
| D43 / T43 | D43 showed blue with no legible text. All diagnostic exits used blue. T43 returned a stack screen. The second log confirmed T43. |
| D44 / F44 | D44 green only confirmed 55 AA. Both MBR and volume have it. F44 failed to show a FAT32 match before the stack screen. Replaying real sectors reproduced D44 green on sector 0 and F44 green on 36224. Actual first game LBA unknown. |
| V45 / P45 | Added bounded partition-relative reads, volume capacity and hidden-sector correction in RAM. V45 green matched 1040e16900415243. P45 black without visible exception. Only the PC walker verified all 2,583,219 bytes. |
| W46 / P46 | W46 intentionally stopped yellow on a write. P46 masked PPOnline.rel in the directory buffer while keeping writes blocked. The user repeated W46 in the report, but separate logs show W46 followed by P46. Second test black. No proof the native game saw the filtered listing. |
| R47 | Added a volatile 44-sector overlay and progress reporting. Installed separately as Brawl 4 - Project+ RAM R47 after user approval. R47.log and a hardware outcome are pending. The memory overlay loses changes at shutdown. |

The old 805b4dc0 value is a stack address. Earlier SRR0 800264ec and DAR 20 place the fault in gfModule::create on RSBE01 Rev 2. Avoid attributing every later black screen to that exception. The separate legacy DSI at 8000ac50 and the white disc error are distinct symptoms.

## How to reproduce on PC

Use a disposable directory with a lab boot.dol, the original USB GCT and the first 256 bytes of gc.txt. The lab P40 input folder is known to work. A compatible R47 DOL also works with the original GCT. The scripts reject unrecognized inputs and never write to the device. Use Python 3 with Unicorn 2, with assertions enabled.

```sh
cd usb-only/lab-r47
python verify.py /path/to/lab-input
python simulate.py /path/to/lab-input
# Optional full-disk image, including MBR, plus reference PAC
python simulate.py /path/to/lab-input /path/to/disk.img /path/to/common2.pac
```

- USB base GCT SHA256 68803b76f9175a74f2e7ed561e509c05e3e410934b32a25c593eceec0ee130f1
- R47 GCT SHA256 7e032059f564f74dc72e67a7d6b3d222b179b670ac60b5f46f843cf11fc7e4bf
- R47 DOL SHA256 3d7a197ff2e00b6b16259e31137e454ce737073f28903b72ee2e2d89c246f696
- R47 gc.txt SHA256 53d6d73206282084f8c6b18db9e55c6fe7f447f1c9da9588585206013adf746f
- common2.pac SHA256 d43d207962592eb914629d0bdb282ae17ade9c2dfd86111973f2b4ae5f9ecc6d

The original P46 write stub returned 0x15 without zeroing a sentinel in the completed count. This can matter if the caller consumes it. W46 does not identify that caller. R47 uses 8192 DMA bytes and 44 records of 516 bytes. Test the allocation lifecycle, exhaustion, cache coherency and concurrent reads. Never enable raw writes with only read-side LBA translation.

## Verification and next steps

- Integration host tests passed for menu navigation, scanner, USB discovery, saved choices, failures, split sources and launch planning. Reconstructed R47 passed the PowerPC config parser and eight mocked scenarios including failed descriptors, retries, missing buffer and rejected sector size. The earlier read-only physical stream test verified PAC bytes, an in-memory FAT entry and readback. The Python FAT walker is separate from native PrFILE2.
- The local stock Dolphin control recognized RSBE01 from split WBFS without SD. The loader probe stopped at IOS58 without confirming R47 execution. The probe image only contained the test app. The integrated Wii DOL compiled. No complete modified Dolphin boot or physical v35 menu test was performed here.
- Please provide Hero’s exact Dolphin revision, DI fraglist changes and fake d2x NAND setup used in the v34 report. The checked-in USB storage patch alone does not document that full setup. Use isolated accounts and a disposable clone. Start from cold boot with no emulated SD or disc, WBFS and Project+ on one USB image.
- Capture VFipdm_disk_physical_write (803ac0f0), VFipdm_part_logical_write (803ad644), return, requested and completed counts, sector, caller and next read. Compare P45 and R47, then toggle PPOnline independently. Require title and menu, plugin load, Direct and rematch before release. Keep SD, physical disc and mixed setup regression tests.
- Replace the lab constants with validated partition discovery. This drive has one type 0C partition at LBA 36224, 241791616 sectors of 512 bytes, 64 sectors per cluster. The directory alias is PROJEC~1. The P46 directory location is specific to this USB. Do not redistribute these fixed offsets as a generic solution.
