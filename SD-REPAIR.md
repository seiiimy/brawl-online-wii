# SD launch and missing menu repair — experimental

## SD test

Open companion/Brawl-SD-Test.html locally in a modern browser. It runs offline.
Select your own apps/project+/loader.dol from Wii 3.2.1. The page checks its
size and SHA-256 before exporting a ZIP with a separate apps/brawl-sd-test
entry. For split WBFS, optionally select the main file and all numbered parts together.
Consecutive numbering cannot prove the last part is present. No game data, loader binary or signing material is included in Git.

On a disposable working copy only, extract the new directory into apps.
Stop if it already exists. Do not replace apps/project+. Use US Brawl
(RSBE01) in the loader's wbfs directory. A file of 4 GiB or more cannot
fit on FAT32. Keep pre-existing split WBFS parts together. No disc or USB
should be connected for this isolation test. Select Brawl SD Test in Homebrew
Channel and check that Project+ and the expected plugin both load. If only
the base title loads, stop. Never agree to format or update in this test.

The [public loader source](https://github.com/Kirbeast/Brawl-Mod-Loader/tree/b7040d758280aaeaee802fb96a5ed0f729d95066)
parses SD mode and a separate quick game ID. Its SD mode also checks for a
physical disc. The official loader contains matching option strings. This
is evidence for a test, not confirmation of identical source or a successful
hardware boot. Check storage and mod access on real hardware. The Windows
guided installer still refuses a game drive as an installation target.

## Wii menu recovery

Only for an otherwise compatible Wii 3.2.1 base with existing directories.
Press A at the repair prompt. Keep power on and reopen Wii Check after
success. A changed resource blocks repair of its own group. The original four files
remain the only startup gate. Once verified, press Wii Remote 2 or GameCube
Y to inspect 13 more screens. The scan only reads files. At the size prompt,
press A to download missing entries or B to cancel. Another press of B on
the normal screen opens report options. Check available SD space before confirming. If the connection
drops, reopen Wii Check and repeat the selection. Each chunk has a local
SHA-256 pin. The checker retries each request at most twice after the first
attempt, syncs each accepted write and rechecks the approved file set and
resume positions. Existing .bwpart bytes must be a sequence of complete
verified blocks or the fully verified file. A torn, empty or changed partial
blocks its group and stays on the card. Preserve the original and inspect
the backup on the PC. This is not filesystem recovery. The Windows base repair remains separate.

The worker requests fixed compressed ranges from the official Wii Lite
archive, checks the decompressed length and digest, and sends at most 512 KiB
per authenticated BWM1 reply. The checker verifies the complete temporary
file against its own SHA-256 pin and checks the destination before renaming.
No supplied URLs, paths or game images are accepted. All 16 PAC files from info2 and menu2 plus the main menu module are covered.
One verified public resource can be reused per warm Worker isolate. Cold starts
can refetch a range. Check throughput and Worker CPU limits before
release. Failures can leave already verified files installed. A retry skips
matching files.

## Validation before release

- Run `python worker/verify_catalog.py --lite LITE_ZIP --full FULL_ZIP`
  with Python 3.12. Without arguments this compares only the two catalogs.
- Run worker/test_worker.mjs with Node 22+ from worker, then run test_assets.mjs
  against the complete official Lite archive. Verify redirect handling, 206
  responses and deflate-raw support on a staging Worker with the actual runtime.
- On Windows run `py -3.12 console/run_repair_matrix.py LITE_ZIP` with
  a C++17 MinGW compiler and bcrypt. The host harness uses temporary paths,
  actual pinned bytes and 38 simulated network cut points. Test real power
  loss, statvfs, fsync and SD performance separately on spare media.
- Compile console/test_repair.cpp with assertions enabled, run only in a new
  empty scratch directory. Run console/run_media.py with the compiled host
  media test. Run the companion suite and packaged setup smoke.
- Build a new checker with a fresh counter on the authorized toolchain. Check
  memory, SD I/O, interrupted downloads, power loss, consent, custom resources,
  missing directories and USB/disc regressions on disposable media. Verify
  independently on Dolphin and physical Wii. Do not ship this draft as build 7.
