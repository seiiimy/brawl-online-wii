# Brawl Online Wii development checkpoint, December 12 2026

This is a development checkpoint. Online play is not ready for a retail Wii.
Brawl Online and its desktop launcher are Sarahkittyy's work. This port builds
on Sarahkittyy's brawlonline.net and Seimy's Wii code. Keep their credits and
upstream licenses in all UI, patches, documentation and releases.

## Product goal and boundaries

- Crossplay between an actual Wii running Project+ and an unmodified Brawl
  Online desktop opponent. Native 1v1 Direct, Friends/invites and Unranked.
  Never create Ranked tickets. Use only isolated test accounts and controlled
  opponents. Keep Seimy's credentials and existing local profiles untouched.
- Low latency over Ethernet, Wi-Fi and tethering. Match upstream early input,
  midpoint suggestions, prediction, subframe timing and real fighter rollback.
  Measure performance, stalls and desyncs. A controlled simulation or two PC
  clients do not establish Wii and desktop interoperability. No zero-lag claim.
- Easy account creation, email verification, login and logout. Shared stats
  between PC and Wii and independent concurrent signed-in sessions. Honor
  the upstream single active presence/search policy. Do not displace the PC
  session silently. Carry the same user into rematches and new opponents.
- The first-time setup should work via the companion or the desktop launcher.
  Support the correct Project+ build, Lite and Full, disc, USB and hackless
  where applicable. Prefer phone or browser pairing without typing passwords
  on the Wii. Mirror the Windows experience using the upstream open source
  launcher components. Give Sarahkittyy visible attribution. Use approved
  branding and assets. No disc images, private data or login profiles in Git.
- Later boots should support automatic verified updates, rollback to the last
  working build and opt-in sanitized diagnostics. Wii history badge and optional
  launcher changes should be ready for Sarahkittyy's review as separate patches.
- Seimy is the lead developer. Send accurate progress to her and the owner
  through the single existing Walter instance. Keep development checkpoints
  distinct from a finished release. The other session owns Walter and both
  Melee projects. Never start a second bot.

## Latest code

This branch is crossplay/input-session in seiiimy/brawl-online-wii. It merges
Seimy's wii-gekko-input b5977b4 and derives from wii-native 917d87a.
Use Sarahkittyy's upstream 8a80bbbc37117056c940709a917b05b4c3c7bb7d.
Apply wii-native.patch, wii-history.patch and wii-setup.patch separately as
needed. The game-code tree mirrors modified upstream files for review.
See HANDOFF.md, GEKKO.md, companion/README.md and desktop-results.json.

The separate Windows application preview 2 prepares the **offline** card
base. Both official Wii archives are pinned and tested. The launcher patch
adds Settings > Mod Versions > Prepare Wii SD card. Twenty launcher tests
passed with both complete cached ZIPs and the Wii history badge. No upstream
PR has been opened. Desktop Netplay uses NETPLAY.GCT. Console packages use
RSBE01.GCT. These are separate builds. Full and Lite archive installation
does not establish game data parity or physical boot compatibility.

## New work after the first handoff

WII_STAGING builds alone can drive a private two-Dolphin test from disposable
accounts. See game-code/PPOnline/tests/test_wii_staging.py. The stage fixture
uses a test-only file bo-test.bin on fresh virtual cards and local server ports.
Use stock Dolphin 2609b, US Rev 2 and the installed clean Netplay template.
The IOS UDP backend avoids inactive DWC sockets. Network heap only, no use of
the desktop allocator's IOS-reserved addresses. The latest staging REL built
at 410880 bytes and requested 439204 of 600000. Budget checks alone are
insufficient for costume and rollback memory.

- --stock or --stock --unranked tests the native mailbox, local matchmaking,
  ENet handoff, picks, setup, Gekko inputs and 600 frames of integer simulation.
  --jitter adds directional 15-45 ms packet delay and drops two consecutive
  packets of every 101. The repeat Unranked run dropped 182, confirmed 600
  per peer and cleaned up. It saw 3 and 0 window stalls. A peer receiving
  every pad early can correctly have zero corrections.
- --stock --scene loads the actual game using the playback CSS entry after
  the preliminary synthetic exercise. The old instant transition read
  0x0000001c at 0x806bf3b8. Delaying alone caused an MMU exception at
  0x801491e8 in the legacy Wi-Fi CSS path. See upstream docs/gameplay
  and docs/game-code.md near line 893. Using Versus selection data during
  playback in online_menu.cpp and allowing 45 CSS frames fixed the observed
  crash. Both stock instances reported two live fighters at frame 240 with
  MMU enabled. Keep invalid reads and exceptions as failures.
- --stock --game adds a Battlefield match, two scripted GameCube controllers,
  native Gekko transport and actual pad writes in the emulated game. It uses
  confirmed inputs with two frames of lead and wait-on-missing. This is
  lockstep. Fighter rollback remains unimplemented. The first run had matching
  pad hashes but a ten-frame offset, divergent final damage and a timeout.
  The original runner's success message for synthetic frames missed the fault.
  tests/check_match.py now checks gameplay independently.
- Staging hooks in online.cpp reproduce HLE_Misc.cpp pacing at 0x800172D0
  and 0x8001730C. They force one logic step per pass during the match.
  Seed the match RNG and serial counter as in GameplaySession.cpp.
  The second run aligned the first 1080 input ticks but had no full result.
  The first scMelee tick still exposes a previous menu counter. The current
  staging code waits for a countdown below 120 before consuming game pads.
  online_match.cpp now logs Game Set from the scene's operator rule.
  Require matching Game Set frames, return to CSS, aligned pad hashes,
  stocks and damage. These sampled traces are not full state checksums.
- Tests that already passed include one million Gekko confirmations and six
  million predicted pads, 700000 rollback fixture frames, 100000 timing and
  wire comparisons, 10000 RNG seed vectors and a 240-frame PC GekkoLib test.
  These are individual vectors and fixtures, not hundreds of crossplay games.
  Desktop-only harness results cover six finished games, 31710 matching
  checksums, 31630 matching pad samples and one recorded failed rematch
  followed by a successful longer-timeout retry.

## Remaining work in execution order

1. See stock-results.json for the sanitized paired traces. The latest
   countdown run hit its 200-second wall-time budget before Game Set.
   All 19 pad hashes aligned through input 2280 at game frame 2399, but
   damage differed at the first observed differing sample, port 0 frame
   1680, raw float words 41100000 and 4189851e. The fault is still open.
   Check RNG drift during loading, initial spawn and controller history,
   task order and the frame-120 barrier before extending wall time again.
   Rerun the full stock pair until it passes with Game Set. Preserve failure
   evidence and inspect the first difference, including any post-game timeout.
   Use longer budgets under PC load. Log positions, action states, timer, RNG
   and every confirmed frame, with a rolling checksum and first mismatch.
   Replace fixed sleeps in the test runner with completion detection. Supply
   a portable runner so the tests do not require a private local script.
2. The --signup --signup-only test PASSED on a fresh local database using
   file-only mail delivery. Keep it in the regression suite.
   signup_flow.py was added to exercise the public API rather than SQL setup.
   Verify email gating, link reuse, connect code, wrong password, concurrent
   tokens and independent logout. Existing --check-badge passed for two login
   tokens, both histories and synthetic idempotent 2-1 reports. This does not
   establish a signed-in Wii UI or real game result reporting.
3. Wire the actual sign-in and pairing UI, logout, profile status, live rules
   and build identity into the non-staging Menu owner. Never ship staging
   fixture addresses or fake hashes. Expose a single active device handoff.
   Complete account lifecycle and menu tests through the actual frontend.
4. Replace the playback and scripted test setup with real CSS input, match
   setup, game barriers and authenticated lobby. Test Direct and Unranked
   against a real desktop client in isolated staging, then controlled Friends
   invitations, cancellations, disconnects, retries, requeue and rematches.
   Connect real game results, retry deduplication and Wii history identity.
5. Implement the real pad-thread sampling and timestamp windows. Connect
   earlyTarget, mid-frame suggestions and Gekko input prediction to the
   actual controller passes. Enforce the negotiated delay and upstream
   packet format. Retain an independent protocol comparison with real PC
   GekkoLib. Expand to hundreds of distinct reproducible scenarios with
   recorded parameters, outcomes and failure cases, including loss bursts,
   reorder, reconnect, several stages, fighters and both controller families.
6. Implement bounded game-state capture, dirty tracking, restore and replay
   callbacks for actual fighter simulation. The desktop region set is about
   60 MB, making seven full copies impossible on hardware. Measure dirty
   state, resource usage, task order, audio, presentation and replay costs.
   Prove real rollback with late input and deterministic state recovery
   before claiming Wii crossplay. Current tests do not establish this.
7. Verify Wii-specific codesets, loader and asset compatibility for each
   official release. Test the boot path with authorized local assets. Do
   not place a staging REL on a real card. Finish branded UI, verified
   self-update, recoverable installation, opt-in redacted log upload,
   accessible network diagnostics and isolated upgrade tests.
8. Keep updating the private branch and both Walter recipients. Publish the
   real hardware build only after the gates pass. Prepare upstream changes
   with test evidence and attribution. Record every hardware-only unknown
   explicitly. Do not transfer unresolved engineering as a user setup task.
