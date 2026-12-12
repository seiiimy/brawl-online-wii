# Wii crossplay handoff, 12 December 2026

**Development checkpoint only. Do not install the test plugin on a console.**
Brawl Online and the original launcher are by Sarahkittyy. Seimy leads
the Wii port. See [CONTINUATION.md](CONTINUATION.md) for the latest commands
and [input-timing-results.json](input-timing-results.json) for sanitized
results, including the failed starts.

**No instalar el complemento de prueba en una Wii.** En Dolphin ya se
completaron partidas de Direct y Unranked contra el cliente de PC con
cuentas temporales y rivales controlados. La Wii emulada espera los
controles confirmados. Solo el cliente de PC vuelve a simular la partida.
La prueba de memoria restaura copias privadas. Aun falta comprobar el
juego en consola, el enlace de la cuenta y las actualizaciones en la Wii.

The Windows [setup preview](companion/README.md) installs Project+ 3.2.1
Lite or Full. It supports sign-in, registration and friend codes on PC.
It cannot provision online access on the card. Use isolated test accounts,
loopback services and a disposable Dolphin card. Keep retail profiles out
of testing. Ranked is excluded. Desktop memory warnings still fail the
strict check even when both games and the history checks agree.

PC sign-in and the disposable gameplay session were tested together.
Upstream on_hello_user replaces an older game connection. Do not rely on
two simultaneous games on one account. The game result reporter in this
test is part of the staging harness. A released Wii must report its own
results and keep the same identity through rematches.

See [short stage tests](heap-matrix-results.json) for captured failures and
subsequent reruns. Check setup, trace, input count, native aborts and PC
warnings separately. A matching partial trace alone is insufficient.

The following sections record earlier milestones and test procedures.

## What to test

Use the README build steps on Sarah's 8a80bbbc37117056c940709a917b05b4c3c7bb7d.
Build in a path without spaces with Python 3.12, GNU Make and Bash.
The native loader uses the existing Network heap and fails if absent.
At 33e21c8 the staging REL is 447,928 bytes and requests 517,996 of 600,000.
This budget does not establish safe runtime headroom for costumes or snapshots.

From the patched upstream root on Windows, with the launcher already installed,
choose a new short local output directory. The helper copies the template card,
stock save files and Netplay boot DOL. No login profile is required.
Use a clean template. Do not share the output or copy it to a physical SD.

    py -3.12 game-code/PPOnline/tests/prepare_dolphin_wii.py "%APPDATA%\Brawl Online\netplay" "C:\Games\Super Smash Bros. Brawl (USA) (Rev 2).iso" game-code/PPOnline/PPOnline.rel "%TEMP%\bo-fresh"
    Dolphin.exe -b -u "%TEMP%\bo-fresh" -e "%TEMP%\bo-fresh\boot.dol"

These are cmd.exe examples. Tested with stock 2609b, US Rev 2, full Project+
template. The NETPLAY.GCT fingerprint matches both 3.2.1 and 3.2.1b.
Two workspace profiles hit an IOS_FS temporary FST rename error. A new
profile under the local TEMP directory reached the Online menu. Lite and
console compatibility are unknown.

## Seimy integration

Merged b5977b4. The menu tick services PPOM. The staging harness attaches
a test identity and transport. It rejects Ranked before creating a ticket.
Direct now runs through the game mailbox into the local matchmaker.
G packets fill Link's confirmed sequence. A hole at frame zero no longer
queues an acknowledgement for frame -1. Advancing remote input extends
liveness even without a new lobby state. A repeated packet does not.
Play consumes contiguous inputs and replays mispredictions from snapshots
provided by the caller. Only the fixture provides that simulation today.

Run tests/test_wii_*.py individually from game-code/PPOnline. See README
for PostgreSQL, ENet and Rust requirements. Recorded results include

- 240 synthetic input frames against GekkoLib including 120 compressed.
- 120 frames of simulated state with two host clients over UDP, dropped
  initial packets, Gekko synchronization, PPOM setup and corrections.
- 100000 wire comparisons, 10000 seed vectors, 1 million confirmations
  against GekkoLib and 700000 deterministic rollback fixture frames.
- Two distinct login tokens for one identity. Both retained their history
  after matchmaking. Synthetic 2-1 Direct and Unranked reports remained
  2-1 after retries. Signup and phone pairing were not exercised.

## Optional launcher SD setup

Apply `wii-setup.patch` to the same pinned upstream tree with git apply.
Open Settings > Mod Versions > Prepare Wii SD card (offline Project+).
The native file picker stays in the main process. Choose a clean destination
with 2.3 GB available. Existing unrelated Homebrew apps are preserved.
Use the standalone Windows companion for individual missing-file repair.
The launcher reuses the upstream resumable download and SHA-256 verifier
and installs from the two official Wii archives. It never uses desktop sd.raw.

TypeScript passed. From the launcher directory, set WII_ARCHIVE_CACHE to
the directory containing the two pinned archives and run Vitest with
src/dolphin/install/wii_card.test.ts and
src/renderer/pages/match_history/match_history_page.test.tsx.
All 20 tests passed, including real extraction of Lite with hackless files
and Full without them. The installer tests used cached archives. The
launcher dialogs and the direct launcher download need a manual UI pass.
The English text needs translation before an upstream release.

## Optional upstream badge

Apply wii-history.patch separately on Sarah's pin and rebuild accounts
and launcher. Run tests/test_wii_staging.py --check-badge and the launcher
match_history_page.test.tsx suite. Both passed locally, including 17 UI tests.
The optional platform field marks only the reporter of a wii-native game
in match history. It is self-reported. Older servers omit the field.
No global profile, presence or lobby badge yet. Launcher development
build used upstream's transparent placeholders for unavailable rank art.

## Desktop evidence

desktop-results.json contains selected metrics from Sarah's gprb_session.py
using the installed Qt Dolphin harness in batch mode with isolated profiles,
Null graphics, single core and gp-v29. These are scripted gameplay sessions
on loopback with simulated network conditions. They bypass matchmaking.
The first two were frame-limited. The timed pair used bad_wifi, delay 1,
one minute and two matches on a single connection. Both reached game set.
All four segments had zero pad and checksum mismatches.

## Native network test

Use WII_NATIVE=1 and WII_STAGING=1 together for disposable profiles only.
The staging build reads a temporary test fixture and only connects to loopback.
It does not sign into an existing profile. Keep these profiles private.
The new IOS socket backend replaces an inactive DWC path on offline boot.
Use the dependencies and paths from test_wii_staging.py and stock_pair.py,
including BO_STOCK_DOLPHIN, BO_HIDDEN_RUNNER, PPHARNESS_ISO and PPHARNESS_PLUGIN.
The hidden runner must launch the indicated executable and terminate it at timeout.

    py -3.12 tests/test_wii_staging.py --stock
    py -3.12 tests/test_wii_staging.py --stock --unranked

Stock Dolphin 2609b, two local server accounts, a matchmaker and real UDP
on one PC. Both Direct and Unranked confirmed 600 sequential synthetic
inputs per side. Direct saw 361 and 360 corrections, Unranked 353 and 352.
The newer pipelined harness feeds suggestions into prediction and injects
stale hints every thirteenth sample. Direct confirmed 600 frames per side
with 599 accepted hints each, 287 and 47 corrections, maximum correction
depth 4 and 2, and no prediction-window stalls. Timing varies between runs.
This checks a small integer simulation. It does not save or replay fighters,
measure controller sampling time or establish game performance.

See [Windows setup](companion/README.md) for the offline Wii card base.

## Impaired link and controller selection

Add --jitter to --stock for a local relay between the two stock Dolphin
instances. Each direction adds 15 to 45 ms and discards two consecutive
datagrams every 101 packets. The fixture writes a separate PPOM lock-in
for GameCube and Wii Remote, verifies the remote controller family and
stage in an isolated PPOM session, then checks the predicted simulation.
The first Unranked run confirmed 600 frames per side and reached correction
depth seven with 2 and 11 stalls. The test process reported a cleanup
failure after both checks passed. Windows retained a D3D cache lock. The
harness now removes the test card first and retries locked cache cleanup.
The repeat passed including cleanup. The relay saw 3831 and 5400 packets
and dropped 182. Both sides confirmed 600 frames, received 567 and 573
accepted hints, made 307 and 319 corrections and stalled 3 and 0 times.
The non-staging REL also linked successfully at 399288 bytes, requesting
427004 of 600000. This is a development build without a live account path.

Desktop auto delay on simulated LAN reached Game Set twice, with 2606
and 3698 matching checksums. The first auto bad_wifi attempt timed out
before Game Set with 3522 matching checksums. Both peers timed out on
the rematch. A separate bad_wifi run with a 240-second timeout and no
other emulator pairs reached Game Set twice with 533 rollbacks and zero
mismatches. The original timeout remains unexplained. Across the complete
desktop log, 31710 checksums and 31630 pad samples matched. Six games
reached Game Set. Inspect desktop-results.json even if the script exits zero.

## Required before a Wii test

1. Authenticate and start Wii networking. Call menu.attach with a live
   account and bound socket, then detach and close outside the game tick.
   Leave the other device signed in but idle. A second active presence or
   queue can replace the first. Do not store account secrets in these files.
2. Publish the actual PPOM session, hook the load barriers and sync block,
   stage selection, RNG, counters and task order. Use the real build identity.
3. Connect the pad thread, early sampling, suggestions and frame clock.
   Provide bounded save, restore and logic callbacks for Play. Measure dirty
   state before choosing a snapshot allocator. The observed desktop region
   set covered 59962084 bytes on Battlefield. Seven full copies will not fit.
4. Confirm checksum parity against desktop in stock Dolphin before packaging
   anything for hardware. Test rematches, Friends, results, updates and logs.
   Keep credentials and game data out of releases.
