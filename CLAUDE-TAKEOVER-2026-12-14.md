# Brawl Online Wii | Claude takeover | December 14, 2026

## Paste into a fresh Claude window

> Take over Hero88go and Seimy’s Brawl Online Wii project. Read this entire guide, Seimy’s HERO-HANDOFF-2026-12-14-EN.md if supplied, and the current repository AGENTS.md. Treat handoffs as evidence and plans. Check live GitHub state before acting. Start with the USB black screen after Project+ Play. Preserve both developers’ work and Seimy’s damaged original card. Work independently on local reproduction and integration while hardware evidence is pending. Keep the goal of real Wii to stock Brawl Online PC crossplay, including Direct, friends, Unranked, training, visible selections, chat and rollback. Ranked is out of scope. Use isolated accounts and controlled opponents. Report actual results, unresolved problems and the next action. Do not release a development plugin, use personal logins or mark hardware as passed from simulation. Stay out of Melee and do not start a second Walter.

**Immediate decision.** Leave the live gameplay channel at Game 3 while investigating. The public-facing symptom starts before Project+ reaches its title screen. The live logger starts only at the game’s main menu. A successful installer, Wi-Fi check, or Dolphin account session cannot explain that earlier failure.

## What to tell Seimy now

“Keep the damaged SD untouched. We’re looking for the verified recovery copy and isolating the USB boot failure. On a healthy setup, open Homebrew Channel → Brawl Online Wii Check online, wait, then exit and reopen if prompted. Minus on Wii Remote or L on GameCube checks again. Check 18 and Game 3 mean the updater is current at this checkpoint. Skip Project+ Update. Game 3 is a menu preview. It can’t do player login or send the new gameplay logs.”

The separate recommendation for healthy test media is specific to Seimy’s damaged card. A second SD is not a general installation requirement. Do not ask Hero’s brother to replace his one healthy card. Preserve custom installs, saves, replays and other games. No formatting, mass replacement or blind reinstall.

## Source of truth and evidence

Private repo [seiiimy/brawl-online-wii](https://github.com/seiiimy/brawl-online-wii). These are the last checked code tips before this document. Fetch again in every new session.

| Track | Verified reference | Meaning |
|---|---|---|
| Shared release | [60f13bf](https://github.com/seiiimy/brawl-online-wii/commit/60f13bf943756ed744877d62f59ca5efb443a81b) | Seimy’s handoff, Windows backup and retry changes. The retry source is newer than the Windows prerelease. |
| Hero’s player lab | [3065ff3](https://github.com/seiiimy/brawl-online-wii/commit/3065ff32569fe9b3786942babc53c6b86a57ad71) | Interactive player, local login harness, live logs, developer builds. Read SEIMY-CHECK18.md and SEIMY-LOCAL-TESTS.md here. |
| Common ancestor | [2007593](https://github.com/seiiimy/brawl-online-wii/commit/2007593ffa900b287ad730af62c51cc8f179446c) | Check 18 and separate signed gameplay publishing. Shared had 3 commits beyond this, lab 18 before this note. |
| [Draft PR 6](https://github.com/seiiimy/brawl-online-wii/pull/6) | b7d2c25, conflicting against crossplay/input-session | Experimental pre-boot Play trace, queue, receiver and artwork. Read launcher-ui/PLAY-TRACE.md there. Port useful pieces individually. |
| [Draft PR 1](https://github.com/seiiimy/brawl-online-wii/pull/1) | b5977b4, targets wii-native | Historical GekkoNet and controller work. Compare before reusing. No blanket merge. |
| [Sarah’s upstream](https://github.com/sarahkittyy/brawlonline.net) | 580a5e2494506cda3887b03735cd043a7a032003 | Source used for client run 190, version 0.2.48, netcode 2. Recheck upstream CI, core and launcher feed before claiming compatibility today. |

On Hero’s PC the workspace is `<workspace>`. `bo-wii` is the lab, `bo-game-release` was detached at 2007593, and `bo-base` is a modified upstream scratch tree at 8a80bbb with local builds, account fixtures and private logs. Never reset, clean, publish or pull over it. A fresh window should not assume the names of other people’s folders or that their GitHub login is Hero’s. On this machine the active GitHub CLI user previously differed from the authorized repo account. Use normal authorized GitHub access. Never print tokens, share credentials or move signing keys.

## First hour

1. **Inventory and integrate privately.** Check incoming commits, open PRs, CI, installed versions and current diffs. Use the commands below in a new folder. Keep the shared branch clean. Post a short status on the agreed private project channel only if authorized.
2. **Trace boot before gameplay.** Review the Play candidate, build a simulation baseline, and isolate the last completed stage using the physical checklist below. Ask only for missing hardware evidence. Work on the installer and local tests while waiting.
3. **Protect recovery.** Confirm the recovery image and files exist and match the original rescue evidence before considering any change to the damaged original. Use temporary folders and isolated emulator images for development.
4. **Repeat the player checks.** Rebuild from pinned source, test login and gameplay, and compare with the stock desktop. Keep a result row per build, platform, account type, mode, peer and outcome. Keep raw evidence private.

### Safe integration starting point

Use a new empty parent folder. These commands create a local integration branch. They do not publish.

```powershell
git clone --branch crossplay/input-session https://github.com/seiiimy/brawl-online-wii.git port
Set-Location port
git fetch origin
git status -sb
git log -4 --oneline origin/crossplay/input-session
git log -4 --oneline origin/lab/dec13-usb-mode-tests
git rev-list --left-right --count origin/crossplay/input-session...origin/lab/dec13-usb-mode-tests
git switch -c integration/dec14-usb-and-player origin/crossplay/input-session
git merge --no-commit --no-ff origin/lab/dec13-usb-mode-tests
git status -sb
git diff --cached --stat
git diff --cached --check
```

Stop on errors and inspect any conflict. At the two pinned tips the trial merge in a disposable clone auto-merged companion/README.md cleanly. The following Windows tests passed **37/37** on that merged tree. No actual integration merge was committed. Repeat after resolving changes. Review both guided setup and advanced options, since clean source merges can still lose UI behavior.

```powershell
Push-Location companion
py -3.12 -m unittest test_setup_retry test_guided test_repair test_snapshots test_live_log test_identity
Pop-Location
Push-Location worker
node test_publish.mjs
node test_worker.mjs
Pop-Location
```

Keep Seimy’s backup defaults, retry limits, recovery, progress, icon and controls. Keep Hero’s USB/disc split, sidebar, account linking, log controls and separate update channels. Compare actual assets before making design changes. Preserve the preferred Walter channel logo and credits “Brawl Online by sarahkittyy” and “Wii port by Hero88go and Seimy”. Check the current UI rather than assuming every earlier request shipped. Work on a private branch or draft PR. Re-fetch before every push. Do not force-push.

## P0 | USB black screen

**Seimy’s report.** Project+ Launcher appears normally, Play goes black, no title or gameplay. USB selected directly also failed. She recalls success before Check 10. No bisect identifies a first bad version. The symptom predates the later directory corruption. Track the red border on exiting Wii Check separately. The old launcher’s Update exception is another separate failure.

**Controlled comparison.** Use only healthy media with a verified setup. Keep the Brawl USB drive, port, game, controller and settings fixed except for the named variable. Record actual Check, launcher and loader versions and hashes, region, GCT regions, IOS outcome, last screen and time to black. Keep private paths and console identifiers out of GitHub.

| Run | Change one thing | Record |
|---|---|---|
| A | Cold boot Homebrew → Project+ Launcher → USB → Play, bypass Check | Title, playable match, exit and cold retry |
| B | Repeat after opening and exiting Wii Check | Same evidence plus any red border |
| C | Compare Auto with USB independently | Selected region and actual path |
| D | Test Homebrew → Brawl USB Play if eligible | Compare the shortcut with the normal menu |
| E | Compare a known working older setup if available | Pin versions and narrow the first failing change |

For D, Seimy’s notes specify US RSBE01, no disc inserted, one complete recognized USB game, verified loader, passing checks and roughly 3 MB free. In Wii Check, A reviews then confirms, B cancels. Return to Homebrew and start the separate shortcut. This path has no Play telemetry. Do not use Project+ Update.

If only D works, compare launch arguments, region choices, WPAD shutdown and IOS handling. If all fail, include media, loader and USB initialization. Read USB-PLAY-CHECK.md, launcher-ui/prepare_play.py and launcher-ui/test_play.py. The candidate checks seek and size, avoids repeated cleanup, limits reload to USB and stops after invalid IOS or reload failure. The baseline reproduced duplicate shutdown, short loader and handoff after negative reload in simulation. Seimy reports 28 baseline and 40 candidate cases **per menu**, repeated for guarded and redesigned UI, plus screen input and 18 download cases. These do not execute the physical jump. Preserve the last known working launch path and compare before changing it.

**Exit condition.** Record title, actual gameplay, exit and repeat cold boot on the affected hardware. If unavailable, label the physical result pending. Do not attribute a freeze to the ISO, SD or netcode without isolating it.

## Seimy’s Windows and SD work

The original English handoff supplied by Hero is dated December 14, ending 15:38:39 Lima. Its local copy was `HERO-HANDOFF-2026-12-14-EN.md`. Its SHA-256 is `dddd1c576359c251b60d2e0edf17af4aa8127019bf217e79cd2a70b0dd75f8a3`. The following rescue details and test counts are from her report. The recovery data itself was not independently inspected here.

* [Windows setup 16fd215](https://github.com/seiiimy/brawl-online-wii/releases/tag/windows-setup-16fd215) is a Windows x64 prerelease. Backups default on, skipping requires confirmation and a card change resets the choice. The PC may show the signed Check 11 bootstrap. The Windows executable is not Authenticode signed. Seimy reports 47 tests plus UI and executable smoke checks.
* 60f13bf adds persistent setup diagnostics at `%LOCALAPPDATA%\BrawlWii\setup.log`, verified cache reuse and volume revalidation. Retry only Windows sharing or lock errors 32/33 on final rename. Stop on I/O errors. Her report lists 54 tests and recovery and executable checks. No separate GitHub release of that retry binary was found. Her cached Lite archive installed and verified 3,713 files in a temporary PC directory. The safe-eject screen does not prove console boot.
* Windows event 507 and temporary zero capacity were recorded around removal. Neither establishes the cause. The two FAT copies agreed, while directory headers for Project+, apps/project+ and apps/brawl-wii-check were invalid. All three were excluded from recovery.
* Earlier rescue verified an image and 14,639 files totaling 7,769,506,680 bytes, including 18 structurally complete replays. 12,172 passed internal checks, 1,352 passed structural or header checks and 1,115 matched the image only. Eleven questionable entries and one partial replay were isolated. The recovery location later became unavailable. Locate and verify that copy before relying on it. The setup app cannot restore personal saves. No healthy replacement card result is confirmed.

| Artifact from Seimy’s record | SHA-256 |
|---|---|
| SD.img at rescue | `0a4953e2e9ee80a40f7c088c2e3a04d8dae3e5b8f80f224772999e1b5da9a3c4` |
| Windows 16fd215 | `8cb05e8e17302a88fc2a95f4fd74d142a9c5abae4f88ab84ab57772f614c7087` |
| Retry initial | `e15a1662d4e7d49ae79143be446cffd2bfce8174c093f562a2cb1c18025ab19d` |
| Retry rebuild | `755e15d3d3ff489eb1b9d3ad1082de2619a0e3b5cc85b0bdf261a0dea8adf89c` |

## Hero’s gameplay work and evidence

| Path | Progress | Remaining proof |
|---|---|---|
| Controller and session logic | Native Wii PPOM menu bridge, UDP worker, Direct codes, Unranked requests, stage setup, early input and rollback experiments. 53dcaea fixed a duplicate battle and postgame crash in earlier tests. | Verify real pads, reconnect, interruption, stock peers and exit on current code. Measure frame pacing, correction cost, memory, audio and video gaps over wired and Wi-Fi. |
| Direct and training | Invite 51 and TrainingGuarded 51 passed native evidence checks against a patched desktop. Each compared 3,696 controller frames and 7,388 fighter checks, one stage load and matching histories. Replay counts 36 and 38. | Scripted isolated runs. Strict matrix stayed red with 120 Wii warnings matching the clean boot baseline. Confirm actual damage, stage 5 late corrections, rematches and history on real player builds. |
| Character select | Hands 45 reported 16 and 24 received positions across two scripted games and 45 and 75 draws. 1,516 and 1,589 compared pad frames, 1,274 and 1,435 early inputs, 4 and 2 corrections. | Stock desktop did not send the tested coordinates. Verify both directions with stock and patched peers separately. Do not infer true opponent movement from a final pick. |
| Player account | ba000ea added companion signup, email verification, sign-in, Link Wii and Unlink Wii, profile validation and matchmaking Hello acceptance before unlocking. A network failure retries. 635ab36 made the local test reproducible. | The lab test writes the profile directly onto an isolated image. It does not exercise the signed installer path or production DNS, account acceptance, PC coexistence or a public match. |
| Live logging | 3065ff3 added opt-in gameplay samples. Final loopback run saved 8 events, 7 connected. Frame and time counters advanced. Windows packaged smoke and rotation/opt-out checks passed. | No physical match, early USB crash capture or complete crash dump. The native player requests 518,044 bytes, only 1,600 under a past failure observation. Exercise large costumes and stage transitions. |

See DEC13-LOCAL.md, dec13-native-return.json, game-code/PPOnline/tests/disc_evidence.py, SEIMY-CHECK18.md and SEIMY-LOCAL-TESTS.md. The earlier lab data describes several different builds. Never combine all their successes into a claim about a single release.

### Reproduce locally

Follow **SEIMY-LOCAL-TESTS.md** from the lab for exact dependency, submodule, patch, database and test commands. Use a fresh native checkout. Apply wii-native.patch to the pinned upstream source, since the port carries selected files. Keep the optional wii-history.patch and desktop-css.patch / desktop-wifi.patch separate from a stock control. Keep disposable server accounts, private logs, game images and personal paths out of commits. Never use Seimy’s or her brother’s login. Use the user’s own game dump.

The following paths were used on Hero’s PC. Replace them on another machine. The original source checkout contains local edits, so prepare a clean native folder for a reproducible rerun. Use a short path and Windows x64, Python 3.12, MSYS2, the pinned toolchain, Rust server binaries, pyenet, PostgreSQL and the stock Dolphin setup described in the test guide.

```powershell
$env:BO_STOCK_DOLPHIN='C:\BrawlLab\Dolphin-x64\Dolphin.exe'
$env:PPHARNESS_ISO='C:\BrawlLab\Brawl-USA-Rev2.iso'
$env:BO_WII_DISC_IMAGE='C:\BrawlLab\lite321.raw'
$native='C:\BrawlLab\native'
powershell.exe -NoProfile -File .\Test-PlayerLogin.ps1 -Source $native
```

Run from the integrated port. The default command builds a **loopback-only** variant. Expect the local signup and verification line, live reports, auth 17, accepted and the final PASS. Review any warnings or guest faults. Keep the 120 boot warnings visible. The local fixture uses PostgreSQL 55479, accounts 18184, matchmaking 43314–43315 and live log UDP 43282. Run one such suite at a time. Use Test-BrawlLocal.ps1 modes Check, Pairs, Invite, Direct and TrainingGuarded per the guide. Do not automate a public queue.

The separate command `powershell.exe -NoProfile -File .\Test-PlayerLogin.ps1 -Source $native -BuildPlayerOnly` builds an unsigned interactive binary and skips the test run. Match it to the actual upstream release and verify before any promotion. Never put the default test REL in gameplay/.

### Logs and diagnosis

| Symptom | First evidence to collect |
|---|---|
| Windows installation | Local setup.log on Seimy’s retry source, exact build, operation and error number. The older app may have no persistent error. |
| Checker or update | Photograph the displayed versions and report receipt. Check opt-in reports in the existing worker REPORTS store via authorized maintainer tooling. Check the workflow run, version, digest and signed response. |
| Black screen before title | Boot comparison above. Draft #6 is a possible separate trace. No in-game log exists until the plugin reaches the main menu. |
| Freeze after menu | With a compatible plugin, choose the SD in the Windows companion, Wii Check → Enable live logs, then keep the window open on the same trusted LAN. Open logs shows `%LOCALAPPDATA%\BrawlWii\check\live.jsonl` and `live-previous.jsonl`. Each rotates at about 1 MiB. The game sends numeric state changes and a heartbeat roughly every two seconds. Last sample loss can mean hang, exit or network loss. |
| Emulator only | Look under the private test run directory for the log, matrix.json, local-0.log, network.log and optional guest-fault.json when generated. Test-PlayerLogin uses temporary storage, so preserve only sanitized summary counts before cleanup. |

Game 3 cannot stream live gameplay. This development option requires a one-time pairing file and a listening PC. It is private LAN UDP, unencrypted, with no automatic forwarding to Walter or Hero. Never upload bo-player.bin, bo-live.bin, pair.bin, user.json, session data, screenshots with private paths, raw SD images or raw RAM. The user-approved account link stores a reusable plain-text play key on a private card. Desktop logout does not remove that link. Unlink removes the local copy. The companion excludes the game and logging profiles from normal backups.

## Remaining work in order

1. Resolve the boot and recovery issues above. Preserve the USB shortcut, original launcher and rollback path. Establish separate evidence for disc, USB, Auto and any requested alternate loader.
2. Integrate the two tracks and repeat installer tests on temporary folders. Test verified backups, opt-out, card swaps, safe cancellation and restore. Keep guided setup to three clear actions. Preserve the original Brawl Online styling where supported and Seimy’s usability improvements.
3. Verify the actual account flow from the companion through a signed compatible game and controlled service acceptance. Confirm signup, verification, connect code, login, unlink, rejection, Wi-Fi loss and recovery, and simultaneous PC and Wii sessions. A private card link currently requires a computer. Test whether a supported remote pairing option is possible. Never ship a development endpoint.
4. Compare a stock PC and Wii from boot through online menus, Direct by code, friends, Unranked, training while waiting, both character picks, costumes, moving hands, stage selection, a match with real damage, results, history, rematch and return. Require controlled peers and isolated matchmaking. Verify on-screen counts, room presence, chat, quick chat, stats and the optional Wii badge separately. Preserve the no-Ranked scope. Confirm which other unranked modes exist in current upstream. Record required PC or service changes explicitly. Never invent peer state.
5. Check rollback under delay, loss, jitter, late corrections and reconnect. Verify early, mid and subframe behavior, monitor memory and large costumes, and capture repeatable timings. Keep fast polling an independent opt-in experiment. Do not present zero latency or perfect parity as established.
6. Finish diagnostics for pre-menu boot, runtime, crash and next-launch reports with explicit consent. Confirm physical Wii behavior, Mac manual and companion flows, and separate vWii support. See CLAUDE-MAC.md, companion/VWII.md and the actual scripts `Prepare Wii SD.command` and `Prepare Brawl ISO.command`. Test supported conversion and FAT32 splitting with valid source images. Do not promise direct RVZ or NKit boot or reconstruction of missing data. Keep working USB games in place.
7. Verify companion self-updates, game updates on current and older clients, failed downloads, interrupted installation and recovery. Recheck Sarah’s upstream on every release. The hosted updater does not automatically port future upstream changes.

## Release and coordination

[Check 18 and Game 3](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c18) were verified through [Publish Wii](https://github.com/seiiimy/brawl-online-wii/actions/runs/49194631069). Prior Dolphin evidence covers 17 → 18, reopen and Game 3 bytes. Check 18 package SHA-256 `8714181185d413ad6bdc8185999983a7202915e04bbe7c33b7257a7d0aa90799`. Game 3 package SHA-256 `9ede3d188b42a9221396cc11db6eae9d54932e808fcf38c5d26cb1be24a021bf`.

The [private development release](https://github.com/seiiimy/brawl-online-wii/releases/tag/dev-live-logs-1) contains BrawlWiiLiveLogsDev.exe and PPOnline.rel. The unsigned REL is for development only. This companion predates Seimy’s December 14 retry work. Do not substitute it for a merged release.

* Dev companion SHA-256 `ebd09a5d1bff3074b9f6c5d61a0bfa5b816d54fd941fc1639c69d8023d012f45`.
* Dev REL SHA-256 `5c3055207c6c90688befc0a8b4e0f4bc39df8ff8eb51cbfc7493b702dbe43ea7`.

Hero and Seimy can trigger the hosted publisher from their authorized GitHub accounts. The shared branch is **crossplay/input-session**. Review .github/workflows/publish-wii.yml, console/hosted.py, console/wire.h, worker/publisher.mjs and worker/worker.js before release. The workflow builds the checker. For gameplay it signs a changed tested binary at gameplay/PPOnline.rel. Source changes alone do not build or deliver a player update. Windows packages and Worker deployment are separate. Older clients receive Game 3 via BWG1. Compatible clients use BWG2. Leave legacy bridge files and both signature checks intact.

**Important release risk.** Pushing a changed gameplay binary there can deliver it to every compatible console. Even without a player binary, merging the lab’s changes to a watched path such as the sparse undo header can trigger a checker release. Do integration work elsewhere. Only promote reviewed, validated work under current owner release instructions. Test signed receipt verification, actual download, recovery and reboot on isolated media. The first hosted Game 4 rollout and hardware install remain unproven. After an authorized release match the exact commit, successful workflow, release assets and downloaded bytes. Never equate a push or tag with console delivery.

Walter already sent the Check 18 handoff, login command and development logging note. Prior receipts were 1581852089716310177, 1581853396380680335 and 1581926563723747390. Use the existing Walter instance only. Check later Brawl-specific messages in context before responding. Keep Melee requests separate. A prior DM does not authorize new external actions. Never send duplicate updates or claim the game is ready on physical hardware without evidence.

**When reporting back to Hero and Seimy**, list exact source and build IDs, the first failing launch stage, which tests used simulation, a patched peer, a stock client or physical hardware, and whether anything actually changed on the live channel. End with the smallest remaining hardware check and who can perform it.
