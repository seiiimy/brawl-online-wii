[Wii Check 16](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c16) · [Handoff para Hero](HERO-HANDOFF.md) · [USB Play](USB-PLAY-CHECK.md)

Abre **Homebrew Channel → Brawl Online Wii Check** con internet. Deja conectados la SD y el USB. Si pide reiniciar, sal con HOME o START y vuelve a abrir la aplicación. Usa − o L para repetir la consulta. Check 16 actualiza el menú, el progreso de descarga y la ficha de Homebrew. La pantalla negra de Project+ sigue en investigación.

## Historical setup notes

For current publication follow [AGENTS.md](AGENTS.md). The downloads and manual signing notes below refer to earlier releases.

# Seimy and Astra | Brawl Online Wii | 12 December 2026

## Paste this into the new Astra chat

> Open https://github.com/seiiimy/brawl-online-wii on branch crossplay/input-session. Read ASTRA-HANDOFF.md first, then UPDATES.md and DISC-TESTS.md. Check git status, fetch and compare remote heads before changing anything. Preserve my changes. My Brawl game is already on USB. Protect my custom SD. Diagnose from the paired Windows PC and photos first. Run companion/WiiSupport.ps1 locally and interpret it without exposing secrets. Check the actual signed release and the installed versions separately. Pick up native Direct and Unranked crossplay, encrypted Wii chat and opt-in crash reporting. Use disposable accounts and controlled opponents only. Never run Ranked. Do not treat the earlier staging matches as proof of release gameplay. Work in this repo only. Report evidence, fixes and remaining risks back to me.

Repository [working branch](https://github.com/seiiimy/brawl-online-wii/tree/crossplay/input-session) | [Windows installer](https://github.com/seiiimy/brawl-online-wii/releases/download/wii-321-g2-c4/BrawlWiiSetupCheck.exe) | [release](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g2-c4)

## Brawl Online Wii setup preview 10

Brawl Online by sarahkittyy
Wii port by Hero88go and Seimy

Download **BrawlWiiSetupCheck.exe**. Let any old backup finish and close
the previous app. The game stays on USB. This release updates Windows
setup and Wii Check. Game 2 is unchanged. Public play and Wii chat are
unfinished. Test with a backed-up card.

- **Already paired** keeps the SD and USB in the Wii. Use the same PC and address.
- **First setup** selects Brawl is on USB or disc, then the FAT32 SD and
  **Back up, install and pair**. Wait for safe ejection. New cards get the
  official Project+ 3.2.1 Wii Lite download automatically unless Full is chosen.
  Both editions include the same launcher for disc and USB.
- **On Wii** leave the PC window open on the same network. Open Homebrew
  Channel and Wii Check. After a self-update reopen it once. Follow the TV.
  Wii Check applies signed builds before you start Project+ Launcher.
- **Open backups** opens the PC folder. Keep the files directory together
  with the .bws lists. Use More options and Restore to an empty folder.
  Backups and pairing files must stay private. Optional timing reports
  remain on the PC. There is no automatic crash forwarding.
- The guided flow validates the launcher, loader, texture and codeset hashes
  plus the configuration and plugin folder before reusing an existing mod.
  This preserves custom content and does not verify the rest of that build.
  Stop on incompatible files and use a spare SD. Never delete an old build.
  More options keeps the manual backup, second drive, restore and Hackless tools.
- The display distinguishes bundled or cached files from private GitHub
  downloads. The latter require a signed-in GitHub CLI with repository access.
  The Windows EXE includes checker 4 and game 2 for offline distribution.


## Older preview 9 and manual setup only

1. Leave the Brawl USB drive in the Wii. Run BrawlWiiSetupCheck.exe on Windows. No Python or admin installation. Do not copy the EXE to the SD. If Project+ Wii 3.2.1 and the paired checker are already on that card, skip to step 3.
2. For initial setup use a spare FAT32 SD if possible. Select **Find SD / USB** and confirm the SD root. Leave backups on. Choose **Lite** for a new card or the existing edition, then **USB**, **Verify files**, **Install missing files**. A conflict means stop and send the exact message. Never format or overwrite custom files. Only selected drives get backups. Leave the game drive alone. The installer downloads the official Wii mod, never a Brawl image.
3. Open **Wii Check** on the PC. Turn on **Receive experimental Wii game updates** once. This setting affects compatible cards paired with this PC. On first pairing only, optionally enable timing reports, then **Install or pair Wii Check on selected card**. Wait for completion, safely eject and insert SD in Wii. Leave the PC panel open on the same private LAN.
4. Homebrew Channel > Brawl Online Wii Check. If it updates itself, exit and relaunch it. Wait for the game module result. Keep power on until finished. Exit and open Project+ Launcher with USB connected. The expected SD paths are apps/project+/boot.dol, Project+/RSBE01.GCT, apps/brawl-wii-check/boot.dol and, after the update, Project+/pf/plugins/PPOnline.rel. Do not extract a Dolphin SD or move a WBFS file onto this card.
5. If stuck, take a photo showing the exact last line and say which step failed. Leave both drives in the Wii. Ordinary updates on an already paired card work this way. A corrupted card, missing checker, lost key or changed PC address can require re-pairing. Restore the original PC address if possible first. No remote repair is available if Wii Check cannot boot.

The current hardware request is **boot and update testing**. Existing USB game setup alone does not establish Project+ USB compatibility. USB mode does not configure cIOS, GX or WiiFlow. Physical USB, SD, WiiFlow, GX, Hackless, Wi-Fi, Ethernet and tethered matches remain unverified. Keep [vWii](companion/VWII.md) separate. Do not install the Wii update channel on vWii.

## Logs on Seimy's or MountainDewBatman's PC

**Preview 10 does not upload gameplay crash logs.** Walter has no automatic crash inbox for this build. The opt-in packet contains a synthetic checker timing result. Logs stay on the paired PC. A missing result is not evidence of a crash. A successful result is not a game health check.

Run these in Windows PowerShell on the paired PC from the repo root. No card or USB access is needed. The first command prints a minimal diagnostic snapshot. It reads no keys, game files or chat. Review it before sending. If script execution is blocked, use the next two commands for the existing timing result. Do not weaken Windows policy.

    .\companion\WiiSupport.ps1
    $p = Join-Path $env:LOCALAPPDATA 'BrawlWii\check\latest.json'
    if (Test-Path -LiteralPath $p) { Get-Item -LiteralPath $p | Select-Object LastWriteTimeUtc; Get-Content -LiteralPath $p }

- Capture before and after launching Wii Check. Save the first snapshot before restarting. latest.json is overwritten, and a previous report can survive a failed boot. UTC timestamps must advance. Build is the checker version that sent the report. After 2 upgrades to 3, relaunch for a build 3 report. Count 120 and failures 0 refer to synthetic restores. SaveTicks and restoreTicks are raw peaks. There is no account, game build, gameplay trace or crash cause in this file.
- WiiSupport.ps1 checks presence of local pairing and game opt-in, GitHub CLI installation, companion process, a TCP 43281 listener and latest timing fields. A listener does not establish ownership or firewall reachability. pcApplicationEvents lists up to ten matching Windows application crash or hang times from the newest 500 relevant events in seven days. Null means unavailable. Empty means no matching events found in that window. Neither describes Wii crashes.
- Optional on-card fallback is sd:/apps/brawl-wii-check/last.txt. Ask for a screen photo first. Never request pair.bin, pair.key, playKey, chat seeds, identity files, entire app folders, dumps, private test directories or card backups. No tester logs were available through Walter at the last check. Keep the two testers' histories separate. An agent linked only to GitHub cannot read either PC or Walter.
- For a real Wii exception photograph the error, SRR0, LR and stack trace if visible. Record local time with zone, checker and module versions, loader, edition, controller, network type, last screen, stage, fighters and rematch number. Redact account names, codes and addresses. Windows Reliability Monitor can provide the faulting EXE version and module for a PC-only crash. Do not paste raw Windows events or process dumps into a public issue.

## First response by symptom

| Symptom | First check and recovery |
| --- | --- |
| No PC link | Leave exactly one Wii Check panel open. Verify the PC still owns the paired address on its home network, private network firewall permits this app on TCP 43281, same LAN and no client isolation. No router port forwarding. No pairing file on this Windows profile means check the original PC/profile. |
| Timing report missing | Reports are off by default. PC game opt-in and SD report opt-in differ. Check UTC and the Wii screen. Ticking a box alone cannot alter an already paired SD. Updates work with reporting off. |
| Local files only | Current EXE includes checker 3 and game 2. For subsequent private releases use GitHub CLI signed in under the correct account with repository read access. Check gh auth status and gh release list -R seiiimy/brawl-online-wii. Never send tokens. Otherwise place the two signed files beside the EXE and reopen the panel or use a newer EXE. |
| No newer module | Verify the PC panel actually shows Game 2 or newer and game updates are enabled. The message alone does not prove installation. If no game check appears, inspect the expected launcher and GCT versions, checker build, pairing and compatibility checks in console/game.h. |
| Unmanaged or changed REL | Stop. Existing plugin bytes do not match a signed receipt. Preserve the card. Reproduce on a spare copy. Do not delete the receipt or overwrite an unknown plugin. |
| Fails after successful update | Compare a backed-up clean 3.2.1 Wii Lite install with the affected image and the same loading method. Confirm whether the launcher reaches Syringe and PPOnline. Compare launcher-only warnings first. Separate USB access failures from plugin failures. |
| Login works, no game search | Windows sign-in does not provision production Wii matchmaking. Do not copy a desktop profile or use a personal account to bypass this. |
| Freeze after results | Record whether CSS, room departure or next search failed. Reproduce with controlled accounts plus rematch. Compare upstream online_match.cpp and online_menu.cpp waiting-room changes, session cleanup and per-round pad resets. |

## Exact source and release provenance

- Seimy leads the Wii port. Sarahkittyy owns the upstream work. Use the development branch above. The release was built at fa0bee5 with live feed test follow-up f05aa8a. The development history incorporates wii-gekko-input b5977b4 and wii-native 917d87a. Do not switch to main or overwrite the other branches. Check new commits before applying an old patch.
- The repository is an overlay. Build against a clean, separate [Sarah source](https://github.com/sarahkittyy/brawlonline.net) checkout. The game 2 upstream is f42d8f011f1386f59bf9f30b1411f1fc23cbec67. Earlier mixed experiments used 8a80bbbc37117056c940709a917b05b4c3c7bb7d. All four patches applied together at f42d8f0. Its 17 newer commits include waiting-room and rollback task ID changes. The older staging results need repeating against the newer desktop.
- wii-native.patch is the actual game overlay. The game-code directory mirrors modified files for inspection. Do not copy that entire tree over a newer upstream checkout. desktop-wifi.patch is the controlled desktop bridge. wii-setup.patch and wii-history.patch cover launcher integration and history badges. These have not been accepted upstream. Preserve notices and attribution.
- [UPDATES.md](UPDATES.md) has the four release digests. Preview 9 EXE SHA-256 535d3e68e8d5084c63d475ecc412a2cae072d0b8b9d988ece8b9272f04a886cc. Game 2 REL SHA-256 89c1ecca76024e83689e2b7ae60ecf297f3c80df03173b90d564aac4eccb6562. Its signed game.bwg hash differs from the raw REL hash. Loader plus module is 405536 bytes with 433900 requested of 600000. The loaded plugin's internal version string is not the release counter.

## What has actually worked

| Evidence | Result and limits |
| --- | --- |
| [Updater](UPDATES.md) | Five checker boots from 2 to 3, including offline, partial transfer, damaged signature, upgrade, restart. Two four-boot game runs tested first install, invalid signature, upgrade and downgrade refusal. One pulled the real private release. Pairing, installed bytes and prior backup matched. Stock Dolphin read the updated REL without injection and linked 100 hook thunks. All 120 startup warnings matched untouched P+ before plugin load. Strict gate remains red. |
| [Card setup](companion/BACKUPS.md) | Lite and Full archive hashes verified. Two PC staging directories backed up and restored, 3917 entries per edition. Backups are private under %LOCALAPPDATA%/BrawlWii/Backups. Restore a .bws snapshot into an empty destination. Existing differing files are refused. |
| [Confirmed inputs](DISC-TESTS.md) | Earlier controlled Wii Lite Dolphin plus patched desktop, Direct via Friends and Unranked, two games each. 11322 fighter checks, 5669 controller comparisons and 4993 early inputs consumed. No measured state or RNG divergence. Worst post-start wait 46 ms. This is local staging with scripted selections. |
| [Prediction](rollback-disc-results.json) | Experimental Direct 189 predictions, seven live corrections, one damage disagreement in 5484 fighter checks. Unranked 405 predictions, 21 corrections, zero differences in 6272 checks. Ports and RNG matched. Peak correction about 15 ms before normal simulation. Keep prediction disabled for release. |
| [Transport](GEKKO.md) | Bounded input comparison against GekkoLib covered 256 sessions, 61440 frames, 2758 drops and 4173 duplicates. This is limited coverage. No claim that all RCEs are ruled out. |
| [Accounts](companion/README.md) | Windows signup, email verification, login, friends, history and independently retained sessions exercised against isolated staging. Copy Direct code does not initiate matchmaking. The harness supplied a temporary Wii identity and submitted results. Production Wii login, gameplay reports and public matchmaking remain open. |

Earlier [continuation notes](CONTINUATION.md), [desktop bridge](DESKTOP-WIFI.md), [ring capture](RING-CAPTURE.md), [compact replay](COMPACT-REPLAY.md), [mixed capture](MIXED-CAPTURE.md) and [results](dec12-results.json) preserve earlier failed experiments and fixture details. Current release facts above supersede old preview instructions.

## Work to pick up

1. **Actual Wii sessions.** Follow game-code/PPOnline/source/wii/menu.cpp, mm.cpp, ticket.cpp, response.cpp, lobby.cpp, link.cpp and stage_session.cpp. Wire authenticated device authorization, rules and true build identity into a persistent non-staging menu session. Keep each PC and Wii login independent and respect a single active presence. Never use staging credentials or pretend a Wii build is a desktop key. Drive actual CSS and report verified results exactly once. Test rematch, leaving and changing opponents. Only Direct, Friends and Unranked with isolated accounts.
2. **Wii player chat is required and unfinished.** A new GitHub-linked Astra conversation is independent of in-game chat. Upstream docs/chat-protocol.md and docs/design/quick-chat.md are the specification. Read core/src/Online/{Chat,ChatCrypto,ChatText,QuickChat,GameBridge}.cpp, launcher/src/common/{chat_key,quick_chat}.ts and server/crates/mm/src/chat.rs. Ten existing launcher tests for presets and chat keys passed. Wii mm.cpp currently omits chatKey, response.cpp skips chat data and ticket.cpp tears down its ticket connection. Use a separate persistent online hello connection, never the short-lived ticket link. Use upstream audited crypto, an install-specific Ed25519 identity, fresh X25519 group keys, signature verification, replay protection, membership, ignore/report and disconnect handling. No plaintext fallback. Keep keys and messages out of logs. Bound packets and UTF-8. Budget memory against the real REL.
3. **Chat acceptance.** Test both directions with two controlled players on Direct and Unranked, including encrypted free text, quick chat, disabled chat, invalid signatures, group changes, late packets, rate limits, reconnect and rematches. Mirror the 16 presets on character select. A first GameCube D-pad press opens a group, second chooses one of four, B cancels, timeout 3 seconds. Do not steal Wii Remote movement, rules-menu input or gameplay controls. Confirm zero fighting-input changes. A PC UI or parser test is insufficient evidence of Wii chat.
4. **Diagnostics.** Add opt-in, bounded versioned gameplay breadcrumbs and next-launch reporting. Test forced interruption, offline retry, replay suppression, power cuts on a disposable image, and consent off. Avoid network or allocation inside exception handling. Redact credentials, chat and personal data. Keep a local PC receipt and require explicit opt-in for any developer upload. No such automated upload exists in preview 9.
5. **Rollback.** Keep confirmed inputs as fallback. Investigate predict-09 port 1 at tick 1097, native 1 percent versus desktop zero, agreeing next frame. Check offscreen damage, camera and task state without masking differences. Effect heap coverage includes dormant pages. Experimental 3 MiB logical coverage retains 736 KiB storage. Clear pending and replay state on round changes. Preserve terminal guards. Keep WII_GC_AGE_TEST separate. Its 1347 measurements were input age only, with no SI polling frequency change. No zero-lag guarantee.
6. **Fix reports.** Reproduce the exact version on a disposable copy. Write a failing regression, apply the smallest change, re-run both modes and card/update checks, record results and residual risk. If no reproduction, preserve the evidence and avoid speculative card or loader changes. Keep Melee and Walter worker code separate. Never start a second bot.

## Build, validate and publish

From the Wii clone, first check git status and compare against origin/crossplay/input-session. Use an isolated upstream checkout with submodules, including BrawlHeaders/OpenRVL, ENet and xxHash. Apply wii-native.patch once from the upstream root. Use existing MSYS2 tooling and game-code/build.sh with WII_NATIVE=1. Unset WII_STAGING and every test flag for the deployable module. For the staging matrix use a separate tree with WII_STAGING=1. Keep test identities, disc, SD images, signing keys and logs outside Git. See DISC-TESTS.md for the exact environment and Direct and Unranked commands. Use a clean launcher baseline and never mute the strict gate.

    git status -sb
    git fetch origin
    git log --oneline HEAD..origin/crossplay/input-session
    py -3.12 -m unittest discover -s companion
    py -3.12 companion/publish_wii.py PATH_TO_SARAH_CLONE

In the patched PPOnline folder run tests/test_wii_gekko.py --matrix, test_wii_mm.py, test_wii_ticket.py, test_sparse_undo.py and test_mixed_gate.py using the setup in CONTINUATION.md. For upstream chat tests in launcher run Electron in Node mode with vitest --run src/common/quick_chat.test.ts src/common/chat_key.test.ts. Retain the on-device and live-peer gates separately.

Follow UPDATES.md for packaging. The release PC holds the nonexportable signing key. An Astra checkout cannot sign by itself. Send a tested commit and reproducible build instructions to the signer. Do not generate a replacement key or commit secrets. Increment game and checker versions separately. Test the candidate locally before publishing, then repeat verify_game_update.py with --live-feed. A signed release push publishes to the private wii-321- channel. Ordinary source pushes never install on a tester's Wii. The companion polls every ten minutes with the panel open. Wii Check applies the update when launched before Project+. The Windows executable itself needs replacing for Windows-only fixes.

For each handback include the exact commit, signed versions, affected tester, steps, sanitized report time, first failure, test results and hardware gaps. If source moves while testing, compare first and keep contributor work intact.
