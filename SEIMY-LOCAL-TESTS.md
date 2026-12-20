# Seimy and Astra • Brawl Online Wii local testing

Development only. Start here in a new window. No SD card, personal login, physical Wii or release key is needed. Keep the shared checker and Game 3 unchanged.

## 1. Prepare the lab once

Use Windows x64, Python 3.12 x64, Git, MSYS2 bash and GNU make, Rust stable with MSVC build tools, and the upstream server prerequisites in server/README.md. Use short paths without spaces. Run commands in a new PowerShell process. Change the paths to match this machine. Start with the small Unit test on a slow PC.

```powershell
$lab = 'C:\BrawlLab'
New-Item -ItemType Directory -Force $lab | Out-Null
Set-Location $lab
git clone --branch lab/dec13-usb-mode-tests https://github.com/seiiimy/brawl-online-wii.git port
git clone https://github.com/sarahkittyy/brawlonline.net.git native
Set-Location native
git switch --detach 9e3d7a67426a1a33a576bf0405b7124010f249d7
git submodule update --init --recursive game-code/lib/BrawlHeaders dolphin/Externals/enet/enet dolphin/Externals/xxhash/xxHash
git apply --check ../port/wii-native.patch
git apply ../port/wii-native.patch
git apply --include='server/*' ../port/wii-history.patch
py -3.12 tools/gamecode/setup_toolchain.py
py -3.12 -m pip install --target run/deps "Cython==0.29.37"
$env:PYTHONPATH="$PWD\run\deps"
py -3.12 -m pip install --no-build-isolation --target run/deps pyenet==1.3.17
powershell.exe -NoProfile -File ../port/Test-BrawlLocal.ps1 -Source $PWD -Mode Unit
```

Stop on any failed command. Use the installed Visual Studio C++ build tools if pip needs to compile ENet. Extract PostgreSQL 16.10 x64 binaries as described in server/README.md so run/postgres-portable/pgsql/bin/pg_ctl.exe exists. Build debug services with `cargo build --manifest-path server/Cargo.toml -p accounts -p mm -p mmclient`. No permanent server or database is needed. Use isolated local services only. The suite uses localhost 55479, 18184 and 43314–43315 plus UDP test channels around 43321–43332. Run one suite at a time. Leave other sessions alone.

## 2. Run from the native checkout

Install the desktop Brawl Online client and set up Project+ in it. Hero used 0.2.46, stock Dolphin 2609b and his own US Rev 2 dump. The stock disc test also needs a separate clean FAT32 sd.raw containing official Wii Project+ 3.2.1 Lite and its apps folder with no PPOnline plugin. The installed desktop card is read separately. Do not point the test at a physical drive. Use the actual paths below on this PC.

```powershell
$env:BO_STOCK_DOLPHIN='C:\BrawlLab\Dolphin-x64\Dolphin.exe'
$env:PPHARNESS_ISO='C:\BrawlLab\Brawl-USA-Rev2.iso'
$env:BO_WII_DISC_IMAGE='C:\BrawlLab\lite321.raw'
$runner='C:\BrawlLab\port\Test-BrawlLocal.ps1'
powershell.exe -NoProfile -File $runner -Source $PWD -Mode Check
powershell.exe -NoProfile -File $runner -Source $PWD -Mode Pairs -Pairs 10
```

Increase to 100 after the small batch passes. Pairs creates up to ten account pairs per run and reuses them. These are transport sessions. They do not launch real games. No live signups, public queue, Ranked or personal credentials.

Build each variant in its own fresh copy of the patched native source with toolchains and initialized submodules, or clean the generated plugin build between variants. Run from the copy's root. Keep the output RELs separate. Use a fresh shell for each build and check the linker output.

```powershell
$env:Path="C:\msys64\usr\bin;$env:Path"
$env:WII_NATIVE='1'
$env:WII_STAGING='1'
$env:WII_PREDICT_TEST='1'
$env:WII_SPARSE_AUDIT='1'
$env:WII_CORRECTION_TEST='1'
$env:WII_TRAINING_TEST='1'
$env:MAKEFLAGS='-j2'
& C:\msys64\usr\bin\bash.exe game-code/build.sh
```

Save game-code/PPOnline/PPOnline.rel as C:\BrawlLab\training.rel. Use training.rel for Invite and TrainingGuarded. For scripted Direct playback only, replace WII_TRAINING_TEST with WII_HAND_TEST and save as hand.rel. For the PC add-on use a separate upstream checkout at 4501437379894081f28b732b0f57889fdf3a2919 with the same submodules and toolchain. Apply only desktop-css.patch and desktop-wifi.patch there. Build in a clean shell with WII_NATIVE=0, WII_STAGING=0 and no test flags. Save as desktop.rel. Never install a test REL on a player's card.

```powershell
powershell.exe -NoProfile -File $runner -Source $PWD -Mode PC -Plugin C:\BrawlLab\training.rel
powershell.exe -NoProfile -File $runner -Source $PWD -Mode Training -Plugin C:\BrawlLab\training.rel
powershell.exe -NoProfile -File $runner -Source $PWD -Mode Invite -Plugin C:\BrawlLab\training.rel -DesktopPlugin C:\BrawlLab\desktop.rel
powershell.exe -NoProfile -File $runner -Source $PWD -Mode TrainingGuarded -Plugin C:\BrawlLab\training.rel -DesktopPlugin C:\BrawlLab\desktop.rel
powershell.exe -NoProfile -File $runner -Source $PWD -Mode Direct -Plugin C:\BrawlLab\hand.rel -DesktopPlugin C:\BrawlLab\desktop.rel
```

PC runs two installed desktop clients on isolated profiles. Training uses the original desktop plugin and the Wii launcher's Unranked command. Watch character select, training banner, fighter, Sandbag, exit to match, game end and history. For a separate comparison run -Mode TrainingGuarded with the same Wii training plugin and -DesktopPlugin pointing to the optional PC add-on. Keep the installed desktop control result separate. The console test sends scripted START pulses on the idle character grid only. Separately test holding START for 30 frames to cancel and verify a new search. Invite uses the training build to test the actual Direct invite, character lock and stage selection against a disposable friend. The PC test selects Battlefield. Leave out -DesktopPlugin and clear BO_DESKTOP_TEST_REL for an installed desktop control. Direct uses the optional PC game plugin, Friends, Classic input, packet loss, jitter and a rematch. The Wii Direct test currently uses a playback seat. Verify ordinary menu entry separately. Neither path validates public matchmaking.

## 3. Read results and continue development

For Invite and TrainingGuarded run the command below from game-code/PPOnline. Replace MATRIX_DIRECTORY with the printed directory and STOCK_LOG with the matching clean boot control. Check the strict result separately. A successful private game still requires a single stage construction, correct signed-in histories and the native grid visible for 60 frames after Game Set. A trial that closes the PC at the end cannot establish rematch support.

```powershell
py -3.12 tests/disc_evidence.py MATRIX_DIRECTORY STOCK_LOG --require-native
```

The tested Wii build asks for 513,780 bytes and has SHA256 57fac446dac1d78d27b8dfcdb1c91e5e69b208723c46ce4efb32ff951aceeedd. A clean archive rebuild reproduced it. The desktop test plugin has SHA256 bd9dbcc9a99cd70ae93898d65a2501460c6ad1ac9d8c2e79f30dd5cb3c239fb4. Do not use the desktop revision for the Wii build. That variant asks for 520,452 bytes, above the observed 519,644-byte failure threshold.

The runner prints a private prefix under native/run. Read its .log and the corresponding matrix.json and local-0.log. The Evidence line names a private temporary directory with 0/network.log, optional 0/guest-fault.json, desktop and captured frames. Treat all raw logs, images and account files as private. Share only filtered metrics and the first failed check. The runner fails when any strict check fails. See DISC-TESTS.md for a clean stock baseline, then use tests/disc_evidence.py MATRIX_DIRECTORY STOCK_LOG --require-hand from game-code/PPOnline for Direct only. Require real movement on both axes for each round. Never suppress a warning to get a green result.

Read DEC13-LOCAL.md and dec13-hand-trials.json for observed failures. Check the first missing scene, then matchmaking role, setup hashes, frame agreement, results and reconnect. The Wii production login attachment is still missing. A successful temporary staging identity does not enable it. Preserve all failing evidence. Do not sign or ship these test builds.

Before editing, fetch both lab/dec13-usb-mode-tests and crossplay/input-session and compare commits. Work on a topic branch. The port stores native sources and the upstream patch. Keep them consistent and verify the patch on a clean checkout. Publish only reviewed release changes through AGENTS.md. A checker push does not update the gameplay module.


## Player build checkpoint

The current patch targets upstream client run 190, release 0.2.48, netcode 2.
Build on the pinned checkout above with WII_NATIVE=1, WII_PLAYER=1 and
WII_STAGING=0. Keep scripted input switches off. The player build uses the
real matchmaking endpoint. Never use personal cards or logins for development.
Use the separate staging build for automated matches. Prior Dolphin match
results used earlier code and do not validate this release.

For release review, check the upstream client run, its source SHA and the
release feed against player.cpp. Rebase and build the matching source when
upstream changes. Never take a version from a profile to override the client
version. The companion accepts only a signed player plugin matching the Wii
Check receipt. Game 3 has no player support. Keep it installed until the new
build has passed controlled account and gameplay checks.

Pending proof includes a linked isolated account accepted by the service,
a controlled Direct match and an isolated Unranked pairing using real inputs,
rollback agreement and return to the menu. Never queue into public matches
for automated QA. Validate the signed update on a copy before rollout.

## Interactive player login

After steps 1 and 2 above, use the patched native checkout with the staging
server binaries and dependencies built. In a fresh PowerShell with
BO_STOCK_DOLPHIN, PPHARNESS_ISO and BO_WII_DISC_IMAGE set to absolute paths, run

```powershell
powershell.exe -NoProfile -File C:\BrawlLab\port\Test-PlayerLogin.ps1 -Source C:\BrawlLab\native
```

The wrapper builds a fresh disposable plugin with only a loopback destination
and diagnostic markers. Never ship that binary. Its source archive lives in
the printed temporary directory and can be discarded after the run. The
test boots the normal player path without the scripted staging profile. It
uses the companion encoder, disposable local email and two sessions. It
does not use the signed profile installer. A successful run prints
`PASS interactive plugin login to isolated matchmaking in stock Dolphin`.

Hero's initial run used the same archive and Python test with manual build
commands. The second used Test-PlayerLogin.ps1 end to end. Both reported
one UDP bind, auth 17 (Authenticated), accepted, and 120 warnings.
Warnings are counted separately. No production DNS, public queue, live login
or real hardware is exercised by this test.
