# Hero handoff | Seimy's USB-only Project+ boot, R49 and R50

**Next action for Hero's agent:** instrument the last loader steps and the first in-game capacity call on hardware. Compare to [the paired Dolphin memory trace](Trace50.txt). R49 still black-screens on Seimy's Wii without SD. R50 has reached Online twice in Dolphin, including a run with memory probes. No R50 hardware result yet. Keep this lab out of the release workflow.

## What we actually know

- [Wii log](R49-Wii.log) came from the physical drive. The six installed files matched the staged R49 files by SHA-256. R49 retained the R48 folder and log name. The FAT clock predates staging, so this log cannot independently identify the last attempt. It shows RSBE01 on FAT32, start LBA 36224, 241791616 sectors, IOS 249 base 56 r65535, code discovery, a 60-byte fragment list, correct disc ID readback, apploader initialization and finally “Shutting down devices...”. It cannot establish a successful jump into Brawl or any read of Project+.
- C39 and H41 reached vanilla on Wii as reported by Seimy. V45 green indicated a common2 header and W46 yellow indicated an attempted write in those separate builds. These observations do not establish full reads on R49. Keep the previous invalid access at SRR0 800264EC / DAR 20, the launcher DSI at 8000AC50 and the current silent black screen as separate symptoms. 805B4DC0 is a stack address.
- The virtual FAT32 volume uses 512-byte sectors, 64 sectors per cluster, same start and length as above, synthetic file placement. No SD, no default disc, simulated d2x titles. The two split lengths observed at 80BD18A8 were FFFF8000 and D3008000. DI accepted RSBE01 with four fragments. The loader path and in-game path both use the same virtual USB. [First run](boot.txt) and [instrumented run](Trace50.txt) show common2.pac (2583219 bytes), PPOnline linked and Boot.pac (64768 bytes). No online match tested.
- The virtual R50.log was just 210 bytes after both successful boots, ending in “Loading config...done”. A file can stop growing long before the game stops. Do not infer a hang in shutdown solely from the last line. Do not write diagnostic logs through a filesystem after unmount.

![Instrumented run, frame 1564](framedump_1564.png)

## Follow the boot in this exact binary

1. The regular checker starts its own loader.dol. This standalone test enters the mod loader directly as apps/bo-ramtest-50/boot.dol via HBC arguments RSBE01, -codespath=usb:/apps/bo-ramtest-50 and -debug=1. Dolphin injected the same argv via a DOL test wrapper. The packaged DOL is the native version. The two launch paths have different setup and must be tested separately.
2. Inside the loader, the split loop seeks to end at 80BD18A4 and consumes the 64-bit result at 80BD18A8. R48 returned -1 for the second segment on the 32 KiB fixture. A direct metadata-size shortcut still failed later and was discarded. R49 changed the FAT mount page count from 32 to 64 at 80B9FCA8 and 80B9FDA0, keeping 64 sectors per page (~1 MiB extra per active mount). Both local 32 KiB layouts subsequently booted. This is an empirical workaround. Check eviction, dirty-page writeback and failed cache fills under fragmentation before generalizing it. No format change required.
3. The active hook at 80BCF3A0 branches to 80CF97C8 and calls 80CF9D88. The candidate descriptor is at 80D2B3E8. The check at 80CF9D2C expects positive capacity and 512-byte sectors. The failure path at 80CF9E74 writes USBE and -1. The success path at 80CF9F30 writes USB2 and fd to 80002FF0/4, then flushes the cache line. In the trace these words change from zero to 55534232 00000004 before SETFRAG. Do not hardcode fd 4.
4. At 80BA17F8 the loader calls the logger. At 80BA17FC the marker is intact. The shutdown path calls 80BD1948 at 80BA181C. At 80BD1968 the close site is a NOP, then 80BD1970 clears the loader's own fd variable. At 80BA1820 the low-memory copy still contains USB2 / 4. A marker alone cannot prove IOS still recognizes that handle.
5. Project+/Source/Project+/FilePatchCode.asm sets /Project+/ for SD lookups. Boot.pac is menu data. The actual USB redirection is the early gc.txt writes plus the GCT driver and the eight PrFILE2 function pointers at 8041F3B8. The logical SD label remains visible in OSReport. This is why changing a launcher path alone does not move in-game reads to USB.
6. In Trace50 the marker survives both drv_init at 803EE2B4 and drv_mount at 803EE308. usb_open checks the marker and fd, calls UMS_GET_CAP, allocates MEM2 and reads LBA 0. The first game read completed at 16:19:714 in Dolphin log time. The driver exposes the FAT32 partition directly and clears the hidden-sector field in the returned buffer. The physical MBR stays unchanged. Game-side writes use a 96-sector volatile overlay. The loader may write R50.log. Never rely on this build for persistent saves.
7. Hero's [Dolphin patch](../dolphin-usb-wbfs-lab.patch) services UMS reads from a host image. Real IOS scheduling, simultaneous DI streaming, native USB behavior, cache visibility and HBC handoff remain unverified. Dolphin can resolve a host read even when a hardware request would stall.

## Next experiment, in order

- Keep both WBFS segments and Project+ unchanged. Use a fresh run ID and capture HBC entry, exact build, last visible screen, elapsed seconds and disc-slot light on video. No reformat or IOS changes.
- R50 ports [Hero's v39 light](https://github.com/seiiimy/brawl-online-wii/commit/ce3330cfb9bbf6193877d44432393f988de59d22) to the RAM driver and limits each UMS read to eight sectors (4096 bytes, formerly 8192). This changes two variables. If it boots, repeat with LED enabled and 16 sectors to separate timing from transfer size.
- If dark, first verify GPIO visibility with a short known preflight pulse. Use distinct checkpoints after shutdown, immediately before jumping, in drv_init, before and after GET_CAP and after MEM2 allocation. The current light brackets UMS_READ only. A dark slot could also mean imperceptibly short pulses. Read back the marker and fd again from the game. Check that later cleanup does not close or recycle it.
- If continuously lit, distinguish one pending read from back-to-back reads with a one-shot checkpoint after the first return and an independent timeout observer. A synchronous IOS call that never returns cannot reach the retry loop. Record LBA, count, outstanding DI operation and return status. Avoid reentering IOS from an interrupt.
- If it flickers then stops, isolate MBR, BPB, FAT chain, entire common2 and plugin link in separate runs. Compare a no-plugin control using the same loader. Retain on-screen errors if available. No real USB writes from the game and no public rollout until hardware passes.

## Reproduction and artifacts

[R50-LAB.zip](R50-LAB.zip) contains only the six standalone HBC files. SHA256 b1cd388129e94ffb79b62ea4c53498305ef360f981cc5c3ed9fa16d2ed7deb3a. No WBFS, NAND, accounts or SDK. [Loader deltas](loader-delta.json) give byte offsets and replacement hex against the exact v38 loader hash, separately for R49 and R50. Never apply these offsets blindly to another build.

Run in this directory with Zig 0.13.0, Python 3, pyelftools and Unicorn. The verifier checks the packaged code against the linked driver and the early writes. Optional argument to verify.py is a local v38 loader.dol for validating both deltas. Run in a scratch checkout. See [captured test output](tests.txt).

~~~sh
zig cc -target powerpc-freestanding-none -mcpu=750 -Oz -ffreestanding -fno-stack-protector -fno-pic -ffunction-sections -fdata-sections -c ram50.c -o ram50.o
zig ld.lld -m elf32ppc -T link.ld ram50.o -o ram50.elf
python verify.py
python test_driver.py
~~~

Use the [private Dolphin lab build](https://github.com/seiiimy/brawl-online-wii/actions/runs/50426352576) with an isolated user directory, simulated 249:56 250:57 251:38, no disc, WiiSDCard=False, USB image only, HBC arguments above, controller A/Start pulses and OSREPORT, IOS_DI, IOS_USB logging. Keep the game local. The probe logger can report the containing block PC. Pair each PROBEMEM with the following PROBE and compare the first two words.

~~~text
DOLPHIN_USB_STORAGE_IMAGE=<local test image>
DOLPHIN_STOCK_LAUNCHER=1
DOLPHIN_PROBE_MEM=0x80002ff0
DOLPHIN_PC_PROBE=0x80bd18a8,0x80cf97dc,0x80cf97e0,0x80cf9e74,0x80cf9f54,0x80ba17fc,0x80bd1968,0x80ba1820,0x803ee2b4,0x803ee308
~~~
