> Historical PR #2 notes. Use [the current handoff](HERO-HANDOFF.md) and [AGENTS.md](AGENTS.md) for the hosted release process. The local signing steps below are obsolete.

# Hero’s release handoff · Wii Check and Project+ 3.2.1 recovery

[Draft PR #2](https://github.com/seiiimy/brawl-online-wii/pull/2) · [Recovery design](https://github.com/seiiimy/brawl-online-wii/blob/fix/brawl-media-check/SD-REPAIR.md) · [Reviewed recovery code](https://github.com/seiiimy/brawl-online-wii/commit/e12b98cc68d3650ee8522b8cce877fda520b8a69)

**Status — unpublished.** No new checker has been signed and the production Worker has not been deployed. The last documented release was Game 3 with Wii Check 7. Read the live versions before choosing a new counter.

**Hero, start here.** On the original signing PC, review `fix/brawl-media-check` against `crossplay/input-session`. Validate recovery on spare media, keep the live signed game package unchanged and release the checker and Windows companion only after the checks below pass. SD boot is experimental. If it fails, leave the shortcut out of the distribution and keep the existing USB and disc paths.

## 1. Confirm the checkout and signing environment

The reviewed base was `a36c5dcee29df2bb6a74d2f37bafcace91d7c7ca`. Preserve local edits and other contributors’ work. If either branch has moved, compare the changes, record the new commit and repeat affected tests.

```powershell
git status -sb
git fetch origin
git log --left-right --oneline origin/crossplay/input-session...origin/fix/brawl-media-check
git diff --stat origin/crossplay/input-session...origin/fix/brawl-media-check
[Security.Cryptography.CngKey]::Exists("BrawlOnlineWii.Check.Release.1")
```

The last command should return True under the original Windows profile. If it returns False, switch to the authorized signing machine and profile. Never use `-Initialize` to replace the signing key. Keep the original private Worker configuration, channel material and signing credentials local. Leave the accounts service and Walter unchanged.

Keep the card that showed WinError 123 out of service. Use a healthy spare card and preserve the original backups. Keep private keys, pairing files, backups, game images and raw tester data out of Git and chat.

## 2. What to test

| Component | Expected behavior |
|---|---|
| Windows setup | Search removable drives for ISO and WBFS headers. Select USB or disc, the correct SD and the installed edition, then choose **Repair missing Project+ files only**. The companion backs up the SD, verifies the official archive, adds missing files and rechecks the result without pairing again. A conflict stops the operation. Guided setup refuses likely game drives. |
| Wii media detection | Scan up to 512 entries per mounted FAT volume. US means an RSBE01 header, other means another Wii header, ? means unavailable or incomplete, and – means no match in the search. Disc presence does not identify the title. |
| Core recovery | The original four startup checks cover the HUD, training HUD, main menu module and main menu. Press **A** at the recovery prompt to restore missing files. Keep power on. Exit and reopen Wii Check when finished. |
| Optional recovery | After plugin verification, press **2** on Wii Remote or **Y** on GameCube to inspect 13 additional screens, including characters, stages, events and title. Review the missing count and remaining KB. **A** confirms and **B** cancels. The scan is read-only. Optional custom screens do not block normal startup checks. |
| Worker | BWM1 requests use fixed ranges from the official Lite ZIP. The Worker verifies the decompressed size and SHA-256. A warm instance can reuse one verified public resource. Cold starts can fetch it again. |

### Recovery after an interruption

Wii Check checks free clusters and reserves room for directory growth. After confirmation it rechecks the approved files, available space and resume offsets. Windows also rechecks the volume and destination before publishing each file. If the drive changes, Windows may leave a temporary copy to avoid writing to the wrong device.

Each Wii block is at most 512 KiB. The checker makes up to three attempts, checks a locally pinned SHA-256 before writing, then syncs and closes the file. It verifies the entire file before and after renaming it. A changed file, missing directory or unverified partial blocks its own group.

| Symptom | Next step |
|---|---|
| Network interruption or Retry download | Reopen Wii Check and confirm the same group again. For optional files, press 2 or Y first. A .bwpart can resume only if every saved block matches the official bytes in order. A fully verified temporary file needs no further download. |
| Rescan SD | Check the card and the proposed file set before confirming again. |
| Partial kept, SD write failed or Read-back failed | Stop writing, preserve the card and check the backup on the PC. Empty, torn or altered partials cannot resume automatically. Never delete a partial just to bypass the check. Wii Check cannot repair a damaged FAT32 filesystem. |

### Isolated SD boot trial

Open `companion/Brawl-SD-Test.html` locally. It defaults to English and offers Spanish. Select the original Wii 3.2.1 `apps/project+/loader.dol`. The page verifies its size and digest. Optionally select one ISO or the main .wbfs with its .wbf1, .wbf2 and later parts. The page flags empty, duplicate and skipped parts. Consecutive names cannot prove the final part is present. FAT32 cannot hold a single file of 4 GiB or more.

Extract the generated ZIP on the PC. Copy only `apps/brawl-sd-test` to a spare working SD. Stop if that directory already exists. Keep `apps/project+` intact. With US Brawl under `wbfs`, remove the disc and disconnect USB, then open **Brawl SD Test** in Homebrew Channel. Confirm that Project+ and the expected plugin both load. A base-game-only launch is a failure. Decline format and update prompts. Keep the generated ZIP private and out of release assets.

## 3. Evidence already collected on Windows

- 23 Python tests passed for detection, guided setup and repair with UI dependencies simulated. Six more passed for preflight with simulated signature and channel responses.
- Desktop C++ tests covered media detection, space checks, a failed sync, a changed plan, a late conflict and a modified partial. Node tests covered Worker framing with test keys, previous update and report routes, cache reuse and corrupt data rejection.
- Official archive ranges yielded 17 byte-identical resources across Lite and Full. All 38 blocks, totaling 17,419,267 bytes, matched the expected content. The warm-cache test used 17 reads. Client and Worker file pins matched.
- All 38 simulated network interruption points passed using Windows SHA-256 and local official bytes. Each retry started at the pending block. All 17 final files matched and no temporary files remained.
- The offline helper passed synthetic media checks and generated a separate ZIP with the verified loader and expected arguments. This does not establish Wii boot compatibility.

**Still unverified** — complete Lite and Full archives, packaged Windows UI, target compilation, staging Worker behavior, Dolphin and physical Wii runs, real power loss and libfat behavior.

## 4. Run the release checks

Use Python 3.12, Node 22+, a Windows C++17 compiler with bcrypt, devkitPPC, libogc, libfat, BearSSL for Wii and a separate Sarah checkout with submodules. Run from the Wii repository root on the reviewed candidate. Replace placeholders with absolute paths. Stop on any failed command. The publisher without `--release` checks upstream compatibility.

```powershell
py -3.12 -m unittest discover -s companion
py -3.12 companion/publish_wii.py "<SARAH_CLONE>"
py -3.12 worker/verify_catalog.py --lite "<LITE_ZIP>" --full "<FULL_ZIP>"
py -3.12 console/run_repair_matrix.py "<LITE_ZIP>"
Push-Location companion
node sd_test.mjs
Pop-Location
Push-Location worker
node test_worker.mjs
node test_assets.mjs "<LITE_ZIP>"
Pop-Location
```

The matrix uses MinGW g++ by default. Append `--compiler zig c++` for Zig. It operates in temporary directories. The previous host run used verified ranges. This command validates the entire Lite ZIP before running.

Compile `console/test_media.cpp` and `console/test_repair.cpp` with C++17 and assertions enabled. Run `py -3.12 console/run_media.py "<MEDIA_TEST_EXE>"`. Run the repair test executable only in a new empty scratch directory.

In isolated Worker staging, verify redirects, HTTP 206 ranges, deflate-raw support, response sizes, latency and memory use, especially for the 5 MB menu. Confirm that older clients still update and that reporting stays off without consent.

## 5. Record release evidence

| Trial | Pass criteria |
|---|---|
| Physical Wii | Test disc only, USB only, both, empty drive and a different disc. Record detection, launch path, plugin version and final screen. |
| Spare SD experiment | Run the isolated trial above with an existing split WBFS and a compatible image if available. Record the last screen and whether both Project+ and its plugin started. |
| Lite and Full | Test each group alone and both in sequence. Cancel with B, compare the inventory, then retry with A. Confirm a custom character menu blocks only optional repair. Reopen and check hashes and absence of redundant installs. |
| Storage and recovery | Test valid and invalid partials, a missing folder, custom files, low space, lost network and a changed drive. Confirm statvfs, fsync and resume behavior after reopening. The remaining KB should decrease. Compare before and after inventories. Power-cut tests belong on disposable media only. |
| Windows | Run the packaged EXE with `--smoke`. Test the wrong edition, a failed backup, a card with game files, offline use and recovery. |
| Dolphin and physical Wii | Record separate upgrade and relaunch runs from the published checker. Test rejection of invalid signatures and downgrades. Confirm that the signed game plugin stays unchanged. |

For each trial record UTC time, commit, build numbers, medium, result, first failure and sanitized evidence. Keep hardware claims limited to configurations actually tested.

## 6. Build and sign on the original PC

1. Integrate reviewed changes into `crossplay/input-session` while preserving contributor work. In `companion`, inspect the version bytes at offsets 4–7 of `channel.current(b"BWC1")` and `channel.current(b"BWG1")` as big-endian integers. Keep the exact live signed `game.bwg`. Choose a fresh checker counter above the live value. Source defaults still refer to 7.
2. Align CHECK_BUILD, defaults in `console/build.sh` and `console/main.cpp`, the signing version, VERSION and META in `companion/console_check.py`, UI labels and release notes. Generate assets with `console/ui_assets.ps1`. Build with `console/build.sh` in MSYS2 using BO_SOURCE, BEARSSL_SRC and BEARSSL_WII.
3. Run `console/sign.ps1 -Version N` in PowerShell with the chosen number. It checks the public key and creates `boot.sig` for the final `boot.dol`. Assemble `checker.bwc` in this order — ASCII BWC1, big-endian 32-bit version, 64-byte signature, then the DOL. Update the bundled pin in `companion/console_check.py` to SHA-256 of the signature followed by the DOL.
4. Bundle that same checker, the license, logo.png, unchanged game.bwg and NOTICES.txt in the Windows app. Test the packaged companion and the Wii upgrade independently. Wii updates do not replace the Windows EXE.
5. Outside Git, stage `checker.bwc`, `game.bwg`, `NOTICES.txt`, `dist/BrawlWiiSetupCheck.exe` and `notes.md` listing the SHA-256 of each asset. Optional files are `dist/BrawlWiiRecover.exe` and `BrawlWii-Mac-Manual.zip`. Only claim macOS support after testing it. Commit version and pin updates and check that the working tree is clean.

Run this **read-only preflight** from the repository root. Resolve any mismatch before publishing.

```powershell
py -3.12 companion/hero_check.py "<CANDIDATE>" --compare-live
```

## 7. Publish and verify

**Production command.** Run only from the clean development branch after the candidate passes the release checks.

```powershell
py -3.12 companion/publish_wii.py "<SARAH_CLONE>" --release "<CANDIDATE>"
```

The command pushes the branch, deploys the Worker, checks its bytes and creates the GitHub prerelease. These actions can succeed independently. If anything fails, inspect both destinations before retrying. Once the live counter advances, preflight rejects reuse. Never force a downgrade or sign changed bytes with the same number.

Confirm that GitHub and the Wii channel serve the intended packages. Test a real download and second launch on a spare card. For `verify_game_update.py --live-feed`, use two distinct valid Game versions with the current one as the destination. This test covers the game package. Verify checker migration separately.

Return the release link, final commit, package hashes, test results for each platform, first failures and remaining limitations. If a release check fails, identify the blocker and which destinations, if any, already changed.
