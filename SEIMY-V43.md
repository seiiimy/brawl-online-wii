# Brawl Online for Wii · v43 / Game 6
December 19, 2026 · Recording notes and engineering handoff for Seimy

## Getting the update

Use the same drive and Homebrew Channel entry that already booted Project+. Connect the Wii to the internet and open Brawl Online for Wii. Let it check automatically. If it is already open, press Wii Remote Minus or GameCube L. Leave the drive connected. If asked to exit, press HOME or START, then open the same app again. An older launcher may go through v42 first. Look for v43 on the launcher itself and Game 6 in the update information. Do not use Project+ Update for this.

## Recording

Start recording before selecting Brawl Online for Wii in Homebrew Channel. Leave controls alone during the 3.2-second opening. A button skips the animation. The launcher runs its checks, then a linked profile can start automatically. Press B during the countdown to stay on the launcher. Without an account choose Play offline with A. Avoid showing your connect code or account details in a public clip.

The opening lives inside boot.dol. No MP4, folder copy, channel file or separate artwork install is needed. This is a silent animated launcher opening. The route is Wii Menu → Homebrew Channel → Brawl Online for Wii → animated opening → launcher → game. A separate Brawl Online tile beside other Wii Menu channels is unavailable. Neither restarting nor Companion registers one. There is no supported channel package to install manually in this release. The older experimental WADs are outside this release and should not be used.

## Multiplayer

If your profile is already linked, keep it. Otherwise sign in through the PC Brawl Online launcher, run it once, then close the game. Connect your Wii drive to the PC. Download [Easy Companion v43](https://github.com/seiiimy/brawl-online-wii/releases/tag/companion-43). Choose **Multiplayer sign-in and Link Wii → Use my PC launcher login**. Confirm the drive and code, safely eject and return the drive to the Wii. The earlier Link Wii ZIP also supports the same Game 6 profile. No need to set up Project+ again.

Keep the drive private. The game profile contains the play key. Never send user.json, bo-player.bin or a drive image. Look for your code at startup and the sign-in message under the Online menu selection. Linking a profile and authenticating to matchmaking are separate steps. With Friends → Direct 1v1 and With Anyone → Unranked are the implemented paths. Ranked, rooms, 2v2 and phone QR pairing are unfinished. The account service needs an approved device-pairing flow before a phone can authorize the Wii.

## Crash reporting

Options → Reports → Tester reports is optional. When enabled, open the launcher online before playing. No manual log copy is required. The launcher obtains a temporary reporting ticket. Game reports use HTTP and can include crash addresses. Game 6 records scene transitions, periodic activity, detected stalls and unhandled exceptions. A stopped CPU or blocked network can prevent delivery. There is no recovered hardware dump for the original v41 crash.

## Repository map

- [Wii v43 / Game 6](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g6-c43) and [successful publisher run](https://github.com/seiiimy/brawl-online-wii/actions/runs/50564123919). Shared branch crossplay/input-session. The main branch is the integration copy. Changes under console/ and the tracked gameplay release inputs can trigger automatic publication. Keep instrumented tests separate.
- 7c5a09a · USB boot and 4 MiB signed receiver. Older 1 MiB launchers still receive the small migration package. The physical USB boot was confirmed at the mode menu on v41.
- 2fb2f87 · Game 6 and launcher v42. The v41 Versus hang was reproduced at Game Set. The HOME overlay requested 852,576 bytes for home_eng.pac with a largest free network heap block of 634,272 bytes. Local Wii matches now suppress that overlay during play, retaining normal Start pause. Read-by-read slot light toggling was removed. See game-code/PPOnline/source/online_match.cpp and usb-only/.
- Game 6 diagnostics are in game-code/PPOnline/source/wii/diagnostics.cpp and worker/worker.js. The deployed worker separates game-, freeze- and crash- events from test events. With authorized Wrangler access, run node pull-wii.mjs from worker/ and keep the output private. At handoff, all 33 stored game events were test events. Check the most recent scene when a freeze has no exception report. A deliberately triggered private emulator fault reached the report store. The release contains no forced trap.
- 196b78d and 5adc04c · PC profile linking and packaged setup. Companion verifies the current bundled checker before writing its executable, metadata and version. A new setup can install the current executable directly. Existing USB users should use the Wii update path. The signed Game 6 plugin remains unchanged.
- 6b60f81 · console/opening.h and channel/ contain the renderer, native textures, layouts, animation and artwork checks. The launcher reads the signed bundle directly before mounting storage. The earlier black strip and all accent marks have been removed. The menu tile artwork is available for future integration with a trusted channel installer. No System Menu registration code or experimental forwarder is shipped.
- For the current baseline use this document ahead of the v40 USB blocker notes. The historical lab numbers are separate from Wii launcher version numbers.

## Verification boundaries

The v42 signed Game 6 USB run passed local pause, Game Set, results, character select, return to Versus and reentry to Online with 13,160 completed reads. The SD development build also passed the return sequence. Game 6 is byte-identical in v43. A full real-console Versus return and Wii-to-PC match plus rematch remain unconfirmed.

Two local login sessions retained the same identity and history. The isolated accounts and matchmaking services returned matching session IDs and working UDP/ENet peers in both Direct and Unranked. Synthetic 2–1 results were deduplicated. Those checks do not establish a public online match. Companion passed 24 tests and the packaged setup smoke test including reinstallation. Both emulated drives upgraded from the signed v42 app to v43. Both installed launchers and plugins matched their signed payloads.

## Published SHA-256 values

- checker.bwc · dffc40cc6397cc84a972c2310486357f79f99eef420216c35b75d7c3be6a6839
- game.bwg · 6908829fe93cff74cee4754931aeead3d094e2e2cd666dd4d8ea8ff60db540cb
- BrawlOnline-Wii-Companion.exe · d359b7573304c63681e58fad059733b97b17b90359b94853d30c284148f01507

## Reproduction and remaining issues

For artwork regression checks run python channel/check.py from the repo root. The two archives rebuilt byte-for-byte. For the Companion suite run python -m unittest test_console_check test_guided test_updates test_identity test_wii_build_key from companion/ with the signed v11 bridge assets available. Worker framing and release checks are node test_worker.mjs and node test_publish.mjs in worker/.

Signed v43 was downloaded through the live update endpoint from v42 on virtual USB and SD. Reopening both updated installations (USB and SD plus disc) showed the clean animation and v43 launcher, then Play offline opened Brawl Online. On USB, all 6,936 instrumented USB reads completed, with zero overlapping reads or write requests. The emulator used an unlinked profile intentionally. The message “Offline. Run Link Wii.bat on PC.” means no valid local profile was read. It is distinct from a connection failure. See game-code/PPOnline/source/wii/player.cpp. The website login session alone cannot approve a Wii. The upstream account API has no device grant or approval endpoint. See [opening](evidence/v43/opening.png), [launcher](evidence/v43/launcher.png) and [Online screen](evidence/v43/online.png). These are Dolphin screens. Its FPS overlay is not part of the app.

A separate experimental Homebrew forwarder was tested outside the release. Its first DOL range check excluded the launcher's entry at 0x80003f00. The revised forwarder did not reach the UI in the virtual USB test. It was excluded from the distribution. No console storage installation was attempted. A supported system channel package and a proven forwarder are still required for that separate route. The signed v43 app runs directly from Homebrew Channel.

If an issue turns up, the useful details are the launcher version, SD or USB, the last visible menu and approximate time. If tester reports were enabled, check the event stream before requesting additional steps or files. There is no need to repeat older USB experiments for a problem that occurs after reaching the game.
