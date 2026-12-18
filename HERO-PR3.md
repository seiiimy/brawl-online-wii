# Hero · PR #3 release and USB Play investigation

[PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) · [Candidate code](https://github.com/seiiimy/brawl-online-wii/tree/8a72de4f844a4ee34f2a3e15314e08c685fa9a75/console) · [USB investigation](USB-PLAY-CHECK.md) · [Recovery tests](SD-REPAIR.md)

**Hero, please validate this candidate on the original signing PC and a physical Wii.** The release goal is a simpler signed update check and clearer USB diagnostics. The physical black screen after Play is still unresolved. Keep the existing signed game module and launcher intact. No release has been signed or deployed for this PR.

Use this guide for PR #3. HERO-HANDOFF.md describes the earlier PR #2. Its build 7 reference is historical. The reviewed source here defaults to Wii Check 10. Read the live channel before choosing the next number.

## Checker update and rollback

Existing Wii Check builds verify the release signature, as does the Windows publisher. The original signing key is required for an in-app upgrade. Do not initialize a replacement key. Use the signed release procedure below.

The new installer takes effect **after** the first upgrade. Test the next upgrade from this candidate to a higher signed test build on isolated media. Check both online and paired-PC paths.

- Verify the downloaded payload before staging and after both staging and installation. A matching check-N.tmp can be reused. A mismatched file is preserved for inspection.
- Verify that previous.dol is preserved when present. In that case the running build is backed up under check-BUILD.bak. An occupied backup path stops the swap.
- Confirm that a short write, failed rename or corrupt final file leaves the old app available when rollback succeeds. A marker failure after verification keeps the new app and displays a warning. Check installed.bin from the PC before pairing.
- A power loss between the two renames can still leave boot.dol missing. Copy the card for analysis and reinstall the verified checker from the matching Windows package before retrying. Never launch an unverified temporary file.

The self-update host tests inject short writes, version marker failures, corrupt data, failed renames, low space and conflicting files. They simulate cryptographic verification. No console build, signing or production deployment was performed here.

## Recovery checks before signing

The checker now verifies prior.bin against game.bwg before restoring a missing PPOnline.rel and verifies the installed bytes again. It checks the old backup against prior.bwg before rotating it. A mismatch can block the update. Preserve all transaction files for inspection. Diagnostic reports derive the plugin version from the live file and its signed receipt. Zero means no verified version was available.

On a disposable SD clone, use known signed builds and prepare each state offline with the console powered down. Keep a separate clean backup. Run twice to verify stable recovery.

| Starting state | Expected result |
| --- | --- |
| Pending game.new, live plugin missing, previous bytes match the active receipt | Restore and verify the previous plugin |
| Same state with a changed prior.bin or wrong receipt | Leave the live slot empty and retain the transaction |
| Custom live plugin and a pending update | Preserve both files |
| New plugin matches game.new after interrupted receipt rotation | Complete the receipt switch |
| Project+ boot.dol missing, pinned stock321.dol available | Show restoration, then use Minus or L to recheck |
| No verified launcher backup and missing boot.dol | Show a missing launcher warning. Preserve backups |
| SD no longer has space after receiving a block | Stop before appending and resume from the verified boundary after space is available |

Host tests passed for the screen, media scan, transaction fixtures, low space during transfer and 38 simulated network interruptions across 17 resources. The transaction harness substitutes signature and hash checks. The resource matrix compares final bytes against verified local inputs. Real signature checks, Wii filesystem durability and USB Play still require hardware validation. This does not recover a missing Wii Check executable. The launcher binary and its pinned hashes remain unchanged.

## 1. Reproduce the USB issue first

A tester using a physical Wii with Brawl on USB reports a black screen after selecting **Play**. Wii Check appeared successful. The installed checker number, stock versus guarded launcher and USB layout remain unknown. No console crash trace was available. Timing reports and a valid local plugin receipt cannot establish successful game boot.

1. Use healthy, backed-up test media. Do not reuse the SD involved in the earlier WinError 123 incident. Record the version shown inside Wii Check, USB status, plugin version, launcher protection message and last successful screen. Redact personal data.
2. Keep the same USB port, drive, SD, controller, launcher and plugin. Compare **Settings → Load Method → Auto** with **USB**, if available. Choose Play. Skip Project+ Update. Record each result and restore the original setting after the comparison.
3. If only Auto fails, inspect the names directly under `usb:/wbfs/`. We reproduced a valid header that passes the checker but misses the pinned launcher's Auto name filter. The new warning is advisory. Do not rename or move the tester's game based on that hint alone.
4. If both fail, compare stock and guarded launchers on separate disposable copies. Keep loader.dol and Game 3 fixed. Trace USB mount, game ID selection, loader read, IOS reload and handoff on a development build. The +/Z launcher guard addresses the separate Update action. Do not install it as a presumed Play fix.

## 2. Verify the new controls

| Test | Expected result |
|---|---|
| Open Wii Check | Automatic signed check still runs. The existing paired-PC fallback is available at launch. |
| Press Minus on Wii Remote or L on GameCube when Check now appears | Repeat the online check without a second launch report, last.txt rewrite or paired-PC fallback. Reopen for the normal fallback. |
| Use an offline connection or reject an update with a valid older plugin installed | The service row keeps the failure visible. The plugin row reports the local verification separately. |
| Open reporting, repair or launcher confirmation | The shortcut cannot bypass confirmation. Check cancellation and subsequent input. |
| Accept a signed checker upgrade | Exit and reopen once before verifying the game module. Check both controller types and TV text visibility. |
| USB, disc, and experimental SD | Verify ordinary launch paths independently. Test recovery and the optional SD shortcut on spare media. Keep the stock launcher available. |

Desktop media fixtures and simulated controller/transport tests passed. The physical Wii, TV layout, target build, signed upgrade and live channel are still pending. Do not describe this release as a confirmed fix for Play without an actual reproduction and successful retest.

## 3. Check the candidate and dependencies

Work from the Wii clone. Preserve all contributor edits. Compare both branch heads with the reviewed base `1936a08e907659606c72e7547ef51b1e57f151a3` and candidate above. The tested source commit is `8a72de4f844a4ee34f2a3e15314e08c685fa9a75`. This handoff adds documentation after the code commit. If code has moved, review and repeat affected tests before integration.

```powershell
git status -sb
git fetch origin
git log --left-right --oneline origin/crossplay/input-session...origin/fix/wii-update-status-usb
git diff --stat origin/crossplay/input-session...origin/fix/wii-update-status-usb
[Security.Cryptography.CngKey]::Exists("BrawlOnlineWii.Check.Release.1")
```

The key check must return True in the authorized Windows profile. Never use `-Initialize` to replace it. Keep private provisioning, signing keys, pairing data, game images, backups and raw logs outside Git and chat.

Run on the reviewed code with Python 3.12, Node 22+ and a C++17 host compiler. Replace placeholders with absolute paths. Run the media executable in a scratch location. Stop and investigate any failures.

```powershell
py -3.12 -m unittest discover -s companion
py -3.12 console/run_update_screen.py
py -3.12 console/run_recovery.py
py -3.12 console/run_self_update.py
$repairDir = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
g++ -std=c++17 -Wall -Werror console/test_repair.cpp -o "$repairDir\repair.exe"
if ($LASTEXITCODE) { throw "Repair test compilation failed" }
Push-Location $repairDir.FullName
try {
    .\repair.exe
    if ($LASTEXITCODE) { throw "Repair test failed" }
} finally {
    Pop-Location
}
g++ -std=c++17 console/test_media.cpp -o "$env:TEMP\wii-pr3-media.exe"
py -3.12 console/run_media.py "$env:TEMP\wii-pr3-media.exe"
py -3.12 worker/verify_catalog.py --lite "<LITE_ZIP>" --full "<FULL_ZIP>"
py -3.12 console/run_repair_matrix.py "<LITE_ZIP>"
py -3.12 companion/publish_wii.py "<SARAH_CLONE>"
Push-Location companion
node sd_test.mjs
Pop-Location
Push-Location worker
node test_worker.mjs
node test_assets.mjs "<LITE_ZIP>"
Pop-Location
```

The publisher without `--release` checks upstream compatibility. The repair test above runs in its own disposable directory. Stop on any failed test. Test Dolphin and the physical Wii separately. Test Windows setup with `--smoke` after packaging.

## 4. Build and sign the checker

- Read the signed live counters from the configured companion directory. Keep the exact live `game.bwg` bytes. The expected game is Game 3. If production has moved, reconcile changes before proceeding.
- Choose a fresh checker number above the live counter. Align CHECK_BUILD in the build environment, console/build.sh, console/main.cpp, the signing version, companion/console_check.py VERSION and META, labels and notes. Never ship changed bytes under an existing number.
- Run `console/ui_assets.ps1`, then `console/build.sh` with devkitPPC, libogc, libfat, BO_SOURCE, BEARSSL_SRC and BEARSSL_WII configured. Sign the tested DOL using `console/sign.ps1 -Version N` with the chosen number. Assemble checker.bwc from ASCII BWC1, a big-endian 32-bit counter, the 64-byte boot.sig and boot.dol. Update the bundled SHA-256 pin over boot.sig followed by boot.dol.
- Package the same checker in Windows setup. Outside Git, stage checker.bwc, unchanged game.bwg, NOTICES.txt, dist/BrawlWiiSetupCheck.exe and notes.md with every asset's SHA-256. Include optional brawl-wii-check.zip, BrawlWii-Mac-Manual.zip or dist/BrawlWiiRecover.exe only if tested. Verify the standalone ZIP separately if included.
- Preserve the existing Worker configuration and all unchanged local assets, including channel.bin, launcher.bin, prep.bin and prep-client.bin. The publisher redeploys the Worker when the checker changes. Verify the existing launcher and game-preparation routes still work. Keep the original service and credentials.

## 5. Publish once validated

Integrate the reviewed changes into `crossplay/input-session`, commit the final release metadata and confirm a clean working tree. Run the read-only comparison against the live channel first.

```powershell
git status -sb
py -3.12 companion/hero_check.py "<CANDIDATE>" --compare-live
```

**Production command** — run only after the checks above pass from the clean development branch.

```powershell
py -3.12 companion/publish_wii.py "<SARAH_CLONE>" --release "<CANDIDATE>"
```

The command pushes the branch, deploys the existing Worker, verifies live bytes and creates the GitHub prerelease. If a step fails, check both destinations before retrying. Never force a downgrade or reuse a released counter. Confirm the live download and second launch on a test Wii. Windows-only changes require the replacement EXE.

## 6. Report back on PR #3

- Final commit, release link, checker and game versions, hashes and UTC time.
- Physical Wii results for Auto versus USB, launcher variant, last successful screen, and whether the black screen remains.
- Minus/L retry, offline status, opt-in reporting, upgrade and relaunch results.
- Separate Dolphin, Windows and Worker results. If blocked, include the first failed step and which destinations already changed. Keep evidence sanitized.
