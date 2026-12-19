# Hero handoff | Seimy | Preview 0.2.59 SYR LAB 5

Private diagnostic source, based on crossplay/input-session d8385453. No live changes, no game or account files, no installer binaries. Do not merge into distribution. The USB now has SYR LAB 5. The last physical boot evidence is LED LAB 4. LAB 5 has only been run in Dolphin.

[Read the 24-hour handoff and installation status](HERO-HANDOFF-24H-2026-12-19.md). Use `python from_preview059.py BrawlOnline-Preview-059.zip lab5.zip` to rebuild from Hero's original ZIP without LAB 4.

## Hardware evidence

The video confirms Preview LED LAB 4, USB for Brawl and P+, Starting Brawl Online and a black TV by 19.75 seconds. Slot pulses at 27.74, 28.63/28.90, 29.80/30.06/30.31 and 31.95/32.22/32.48/32.73 s decode to 1, 2, 3, 4. Last pulse ends near 32.87 s. The slot leaves the frame around 35.6 s. Later timeouts remain possible. The last group means a non-null module pointer returned at 0x8057F28C. It cannot prove that Syringe started. The hardware launcher trace ends at Play, imageSD=0. Read-only verification found the LAB 4 DOL and all four pluglab RELs byte-identical to the local control.

Earlier comparisons replicated the two actual WBFS parts and 3664 measured file placements. FAT32 has 512-byte sectors, 32 KiB clusters, partition LBA 36224, two FATs of 29509 sectors. Physical header at LBA 92232810 matched common2.pac. PlacedOld and PlacedNew each read all 5046 sectors of that file and reached Online. This did not reproduce the physical failure. LAB 5 used the original isolated simulator fixture, not the placement replica.

## LAB 5 signals, different from LAB 4

Watch from Play until 20 s after the last group. Keep the slot in frame. The diagnostic replaces four Syringe OSReport targets in the in-memory sy_core REL on the USB path. No persistent edit to common2.pac or PPOnline.rel. The original early 1/2/3 markers are disabled to keep the timing impact down. They mean something different now.

| Sequence | Interpretation |
| --- | --- |
| 4 | Archive lookup returned and expected initializing relocation matched |
| 2 | Syringe prolog reached its initializing message |
| 3 | Syringe about to enumerate plugins |
| 1, 1, 1, 1 | One separated pulse per loaded-plugin report. Order is filesystem-dependent |
| 4 | Syringe reached Done. It can report Done with missing plugins, count singles too |
| Repeated 5 through 14 | LAB 4 terminal errors retained. 14 now includes a relocation mismatch |

In Dolphin the singles followed AsyncRSP, lavaInjectLoader, lavaNeutralSpawns and PPOnline respectively. The REL file lengths are 7080, 2272, 2240 and 508688 bytes. PPOnline opens twice, first as the outer loader (module 0x5051), then the nested module 0x5050 at file offset 0x1020. The embedded prolog ran at 0x90F583D8, linked at 0x90F2E9C0, 115 hook thunks. The successful traces contain four singles followed by Done with r4=4. A trace can establish the order in Dolphin only. These pulses add delays and suppress four console messages. The slot lamp itself has not been observed on physical LAB 5.

## Clock evidence

No exact repro, source patch or failing clock address from Hero was found in the inspected handoff. Do not equate the RTC, the PPC time base, network timers and the launcher's rollback timing check. The first recurring PPOnline timer block in this trace begins at 0x90F41F28. The low time-base read at REL file offset 0x1458C is followed by unsigned delta, division by 60750 and remainder carry. The baseline observed 1044 visits to that block. The 2038 run observed the converted counter at 0x90F41F88 progress from 41171 to 41187 to 41204 ms.

clock_vectors.py executes the original arithmetic in Unicorn with supplied tick samples and relocated scratch data. It passed 12000 synthetic frames and eight boundary cases. Normal 32-bit wrap works. A backwards change from 1000 to 999 ticks produces 70699 ms plus 3045 residual ticks. A frozen input adds no time. This is the measured arithmetic, not evidence the hardware timer went backwards. Instrument the first raw tick, previous tick and accumulated milliseconds. Seed the first sample at initialization if the intended epoch is plugin start. Do not change networking time semantics or clamp long frames without paired PC tests.

Failed controls matter. An initial diagnostic guard comparison had the wrong high half and was fixed before the recorded success. Changing the embedded copy alone left the existing plugin active. Changing both lab copies triggered Preview version changed before launch. Neither run tests a frozen in-game clock. The local fixture plugin was restored and hashed. No modified plugin is distributed.


## Dolphin results

SD disabled, no default disc, split WBFS and Project+ on a local USB image, emulated IOS 249 base 56, injected HBC arguments and existing lab save. No matchmaking or account operations. The 60 unresolved read warnings during the loader persist on successful runs.

| Run | Configured RTC | Outcome |
| --- | --- | --- |
| SyrBoot | Default | Online, frame 529 |
| SyrEpoch | 946684801, 2000-01-01 00:00:01 UTC | Timed out before launcher, no frames or Syringe trace. Different stage from Wii. Single observation |
| SyrDay | 946771200, 2000-01-02 UTC | Online, frame 529 |
| SyrFuture | 2147483648, 2038-01-19 UTC | Online, frame 529 |

## Reproduce

Use only the exact private LED LAB 4 package, never the release app. Python 3, no device attached required. The builder checks the input and output. Preserve the original package. The output is a research build for this exact USB setup only. Review before hardware use. No SD regression run for LAB 5.

```
python make_lab5.py Preview059-LED-LAB4.zip lab5.zip
python clock_vectors.py PPOnline.rel
python trace5.py dolphin.log
```

Use Unicorn 2.1.4 for the CPU test. Hero Dolphin probe addresses for the local trace checker follow.

```
0x803ee9a0,0x803eea0c,0x803eebc8,0x803eebd0,0x803ee9fc,0x8057f28c,0x803ee200,0x803eea18,0x90f583d8,0x90f41f2c,0x90f41f48,0x90f41f88,0x90f41fd8
```

SHA-256 values

```
LED4 DOL b93c4cc08187eae9f190d0b845a09894b267308894922dde0f247082f6ec216a
SYR5 DOL bee650f7c4ddf2a602efd82510c9798eb06ae55670cb46621c6e835bd593bec3
PPOnline 630c6210bb57a812dfecab52a5ff9c8c913311a88ad67f117001cf0408c42425
sy_core 12e3216688228b6e5c661fad221ddf0c46b91d9f36336242380a29fa4dbef726
```

## Next decision for Hero

If 4 then silence, inspect sy_core relocation and prolog before its first log. If 2 then silence, check constructors and initial patches. If 3 then fewer than four singles, record the real directory enumeration and bracket module read, link and prolog for the missing item. If the final 4 occurs, prioritize the first PPOnline update, timer values, later file reads and scene transitions. Preserve the USB timeout and original SD path. No firmware change is warranted.
