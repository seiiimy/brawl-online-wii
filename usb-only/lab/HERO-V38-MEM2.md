# Seimy to Hero | USB-only black screen after v38

Seimy tried Play with no SD and saw black with no text. No error code, elapsed time or trace is available. Verify the installed GCT first (v38 prefix 61e8f0bd, 105096 bytes). We have not established which path the console took.

## Scope

Review branch lab/seimy-v38-usb-mem2 based on main 14e7c9b31066bc7a1fbbda54d5e4b0984f29f3ae. Reference driver 0352685. Game 4, updater, signed releases, console headers and generated GCT are unchanged. This is a source experiment. Do not distribute the ELF as an app or install this branch as a Wii update.

V45 previously recognized a common2 header. W46 reached a write request. Neither proves the cause of this hang. v37 acknowledged writes without persistence. v38 retries a returned error 32 times, but a synchronous IOS call that never returns cannot reach that logic.

## Findings and changes

- Forced all heap calls to return null. Stock v38 mounted successfully then returned 0x15 on the first read without OSFatal. It also accepted a last allocation in MEM1. The candidate stops with BO USB no MEM2 and the final address instead. This identifies allocation failure, it does not add RAM or prove the console ran out of it.
- The old count pointer was 16 bytes past the LBA. Reuse the capacity word after the synchronous capacity query to separate them onto 32-byte boundaries. Strict alignment is a simulated constraint, not an observed d2x requirement.
- Removed duplicate vector setup and the dead write path in xfer. drv_write still acknowledges without USB persistence. OSFatal now has a halt fallback. No change to retries or handoff.
- Initial build used 2880 blob bytes, too large. Final default 1696 + 1056 = 2752 bytes. With unchanged packaging overhead the estimate is 105128 of 105176 bytes. Rebuild and measure the real GCT, including installer offsets, table and guards. Never substitute raw blobs into v38 at its old offsets.

## Reproduce from repo root

Use Zig 0.13.0, Python 3.12, unicorn 2.1.4 and pyelftools 0.32. Save the stock usbfs_codes.txt before regenerating. This comparison expects its original 2720-byte payload.

```sh
zig cc -DLAB_STOP=0 -target powerpc-freestanding-none -mcpu=750 -Oz -ffreestanding -fno-stack-protector -fno-pic -ffunction-sections -fdata-sections -c usb-only/usbdrv/usbdrv.c -o drv.o
zig ld.lld -m elf32ppc -T usb-only/usbdrv/link.ld drv.o -o drv.elf
python usb-only/lab/verify_v38_mem2.py drv.elf usb-only/usbdrv/usbfs_codes.txt
```

For each diagnostic set LAB_STOP to 1 through 4 and append the same number to the Python command. The harness executes compiled PPC instructions with mocked heap, IOS, time base and OSFatal. MBR is synthetic with partition start 36224. Normal reads check 17 sectors split 16+1 and a no-op write. Recovery injects 31 failures then success. Hang explicitly stops at first read to model a pending request. It is neither a timeout implementation nor a successful recovery. The first two columns after each case are stock and candidate (result, read calls).

```text
recover ('OK', 34) ('OK', 34)
normal ('OK', 3) ('OK', 3)
mark ('BO USB no USB from loader 00000000 00000004 00000000', 0) ('BO USB no USB from loader 00000000 00000004 00000000', 0)
cap ('BO USB capacity 00000004 00000000 00000200', 0) ('BO USB capacity 00000004 00000000 00000200', 0)
fail ('BO USB read error 00000001 00000000 00000001', 32) ('BO USB read error 00000001 00000000 00000001', 32)
hang ('IOS pending (simulated)', 1) ('IOS pending (simulated)', 1)
oom ('silent read 0x15', 0) ('BO USB no MEM2 00000000 00000000 00000000', 0)
mem1 ('OK', 3) ('BO USB no MEM2 80710000 00000000 00000000', 0)
alignment ('BO USB read error 00000001 00000000 00000001', 32) ('OK', 3)
[('.blobA', 1696), ('.blobB', 1056)]
BO USB before cap 00000004 00000000 00000000
[('.blobA', 1152), ('.blobB', 160)]
BO USB after cap 00000004 0E6CA080 00000200
[('.blobA', 1312), ('.blobB', 256)]
BO USB before read 00000004 00000000 00000001
[('.blobA', 1728), ('.blobB', 640)]
BO USB after read 00000000 00000000 00000001
[('.blobA', 1728), ('.blobB', 672)]
```

## Next steps

1. Rebuild with the project toolchain and regenerate the embedded driver in an isolated lab copy. Verify both linker limits and total GCT. Run the USB WBFS streaming Dolphin matrix with no SD, confirm common2, plugin, menu and zero UMS writes. Repeat with SD as control. No full Dolphin boot or physical validation was performed here.
2. Confirm the display works. Separate LAB_STOP builds deliberately stop before capacity (1), after valid capacity (2), before first read (3), after first read returns (4). Compare on identical cold boots. A visible 3 but missing 4 suggests a blocked first read. If 4 appears, check its result and instrument later reads and plugin initialization. If 1 never appears, trace loader shutdown, driver installation and display first. Do not infer a dead IOS from black alone.
3. Keep experiments separate from the stock Project+ folder. Check real hardware and online regressions before proposing a release.
