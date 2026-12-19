# Brawl Online Wii | Hero handoff | 19 December 2026

**Window** 18 December 18:05 through 19 December 18:05, UTC-05:00. This covers Seimy's available local evidence and the private investigation branch. It cannot cover unpublished work on another PC.

**Current state** Seimy's USB now has **Preview 0.2.59 USB SYR LAB 5**. The last physical video was LAB 4. LAB 5 has reached Online in Dolphin but has no physical result yet. The persistent black screen is still open. Do not push these changes to the live updater.

[Private lab branch](https://github.com/seiiimy/brawl-online-wii/tree/lab/seimy-syringe-led5-d8385453/usb-only/lab-syringe-led5) · [Detailed notes](README.md) · [Sanitized results](results.txt)

## First action for Hero

Use your original BrawlOnline-Preview-059.zip as input in this folder. The new offline builder includes all cumulative changes. It removes the previous requirement to obtain Seimy's LAB 4 ZIP.

```sh
python from_preview059.py BrawlOnline-Preview-059.zip Preview059-SYR-LAB5.zip
```

Rebuilding from the original ZIP reproduced the tested package byte for byte on Seimy's PC. Different compression libraries can change the ZIP hash. Compare extracted payloads first. No ROMs, user files, credentials, videos or private binaries were committed.

| SHA-256 | File |
|---|---|
| `fc14cd4b8a450f640cf087a7f7223e5fdee798a626eb422eb75f0d0e9ef00204` | LAB 5 ZIP |
| `bee650f7c4ddf2a602efd82510c9798eb06ae55670cb46621c6e835bd593bec3` | apps/bo-preview/boot.dol |
| `d4bab922307bc7350e93549457880532504396f05caa9ffee2e6741181146bb7` | apps/bo-preview/meta.xml |

## Work completed during the window

1. **Preview 059 and Colors.** Red without readable text on the console. The original fatal path shared a color. The instrumented physical run showed purple, consistent with partition rejection. That alone did not identify why.
2. **FAT32 LAB 1.** Allowed a one-sector capacity discrepancy while retaining range checks. On hardware, Play still led to a black screen. The launch log ended at Play with USB selected for both Brawl and Project+.
3. **Reader LAB 2 and Guard LAB 3.** Applied Hero's observation about Project+ checking SD state. The USB path checks the installed USB reader. Guarded a missing module before the plugin name write. A simulated failed mount fell back to stock common2.pac (2584018 bytes) instead of the mod archive (2583219). A bounded media reinsert and stat retry recovered from a single injected refusal. Persistent refusal reached K. This cannot recover a request that never returns.
4. **Storage comparison.** The two actual WBFS parts use 2 MiB blocks. Reproduced 3664 measured file positions, FAT32 geometry and the split in an isolated image. All 5046 sectors of the mod archive were read in the placed-image tests. The failing physical build also booted in Dolphin. No evidence here warrants reformatting or replacing cIOS.
5. **LED LAB 4.** Verified 56 GPIO cases, normal emulated boot and deliberate missing capacity/read completions (6 and 11 repeated). Seimy's physical video showed groups 1, 2, 3, 4 between 27.74 and 32.87 seconds. The last marker confirms a non-null archive module lookup. The camera left the slot around 35.6 s. A later timeout is still possible. No on-console evidence yet confirms Syringe initialization or PPOnline entry.
6. **SYR LAB 5.** All four RELs on the physical drive matched the control before installation. Redirected four Syringe report targets in RAM. The diagnostic now covers initialization, enumeration, each successful plugin report and Done. Confirmed two PPOnline reads and the nested module link in Dolphin. No change to PPOnline itself in the installable build.
7. **Clock.** Default, Jan 2 2000 and Jan 19 2038 reached Online. Jan 1 2000 at 00:00:01 UTC stopped before launcher in one run. It does not match the hardware stage. PPC arithmetic passed 12000 frames and eight boundary vectors. One backward tick becomes 70699 ms under unsigned subtraction. Natural wrap worked. We have no evidence that the Wii did this or that this is Hero's exact clock issue. Altered-plugin trials were invalidated by reuse or validation and are excluded.
8. **Installation at 18:04 local.** LAB 4 was backed up on the PC. Only the two Preview files were replaced. Both hashes were read back. Seven controls stayed identical including the regular app, loader, game.bwg, both GCTs, common2.pac and Preview PPOnline.rel. The standard installation remains available. No firmware operation, online match, SD regression or public deployment.

## What to ask Seimy for

One cold start without SD or disc. In Homebrew Channel verify **Brawl Online - Preview**, version **0.2.59 USB SYR LAB 5**. Film the slot continuously from Play until at least 20 seconds after the last group. Stop on failure. LAB 5 replaces the old 1-2-3-4 sequence.

| Expected order | What it means |
|---|---|
| 4 | Archive module returned and initialization target matched |
| 2 | Syringe reached initialization |
| 3 | Plugin enumeration about to begin |
| Four separated singles | One per loaded plugin report. Do not infer identity from order alone |
| 4 | Syringe reached Done. Check the preceding count too |
| Repeating 5–14 | Terminal diagnostic. Record the group and timing. 6 is capacity timeout, 11 is read timeout, 12 is exhausted read retries, 14 includes target mismatch |

If the final group appears, bracket the first update, timer baseline, later reads and first scene transition. If fewer singles appear, record actual directory order and bracket the next REL's open, read, relocation and entry. If the first group never appears, compare LAB 4's earlier markers and the new relocation check. Delays from the pulses can change timing. Keep these builds private pending hardware confirmation.
