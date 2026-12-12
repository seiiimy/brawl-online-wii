**[Preview 11 recovery, direct Wii updates and current handoff](../ASTRA-ADDENDUM.md)** | [Download](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g2-c6)

The current guide supersedes older setup instructions below.

# [Wii Check 3 and automatic game updates](../UPDATES.md)

## Archived Wii Check 2 instructions

This separate Homebrew Channel timing test measures 120 synthetic memory corrections on a Wii. No game or account required. It does not install online play, enable fast polling or modify Project+. Keep a backup of the card.

## En la Wii

1. En Windows abre BrawlWiiSetupCheck.exe, selecciona tu SD y pulsa Wii Check. Para enviar solo los tiempos al PC, activa la casilla. Pulsa Install or pair Wii Check on selected card.
2. Expulsa la SD de forma segura. Deja abierta la ventana en el PC. Usa la misma red privada y permite TCP 43281 en la red privada.
3. En Homebrew Channel abre Brawl Online Wii Check. Espera el resultado. Sal con HOME o START. Comparte solo una foto del resultado o apps/brawl-wii-check/last.txt. Nunca compartas pair.bin.
4. Para probar sin PC, extrae WiiCheck2-Offline.zip en la ra?z de una SD sin una instalaci?n anterior del comprobador. No necesitas instalar Project+ para esta prueba.

## Windows and offline use

Select the SD in BrawlWiiSetupCheck.exe, open Wii Check and install or pair. Eject safely and leave the panel open on the same private network. Start Brawl Online Wii Check through Homebrew Channel. HOME or START exits. Alternatively extract the offline ZIP to a fresh SD root. Extracting over an existing installation retains its pairing.

Timing reports are optional and stay on the paired PC under %LOCALAPPDATA%/BrawlWii/check/latest.json. The local SD report is apps/brawl-wii-check/last.txt. Keep pair.bin private. Subsequent launches can install newer signed **checker** versions from a newer companion at the paired PC address. Re-pair if that address changes. The checker preserves previous.dol on update. There is no game updater in this preview.

Dolphin 2609b restored 120/120 synthetic checkpoints in build 2. A signed upgrade preserved the previous file and a separate invalid signature test left the installed file unchanged. Hardware timings remain unverified.

## SHA-256

- BrawlWiiSetupCheck.exe `a35c4dfbde04b2ad692730cda78b87aae453142d844e841b33ef14c93e046653`
- WiiCheck2-Offline.zip `c1cf664fabb1daacf48fae666f9ad2b53ded6a504601500c9524b4a4a5a9d2cc`
- boot.dol `22cc721db3156f700e02142c1ffcb432ea70a47bce601b730c55f3a610ac3d72`

## Same-card restart verification

The [five-boot test](../companion/verify_console_update.py) used an older
signed-update capable build, a disposable FAT32 image and a local paired PC
on the private network. Set BO_STOCK_DOLPHIN to the stock Dolphin executable
and run the following from companion with mtools available in WSL Ubuntu-24.04.

    py -3.12 verify_console_update.py OLD_DOL NEW_PRIVATE_EVIDENCE_DIRECTORY

[Recorded results](../companion/update-results.json) include each installed
SHA-256. An unavailable PC, a partial TCP reply and a bad release signature
left the original boot.dol intact. A valid signed upgrade installed build 2.
The final boot used the installed file extracted from the same FAT32 image.
Both the old executable and the original pairing were still present.
The PC received the build 2 report with 120 successful synthetic restores.

Only this checker updates. Each launch needs the paired PC panel for the
update check. A newer signed checker must be present in the companion.
This test did not simulate loss of power during an SD directory change.
Keep the backup and leave the card inserted until the app finishes.
The test directory contains private pairing material. Share only summary.json.

Run the same command with --no-reports and a fresh output directory to
exercise the opt-out path. The [four additional boots](../companion/update-private-results.json)
reject the wrong nonce with a valid MAC and a damaged MAC, then upgrade and
restart. The test reads request bytes to verify empty metrics and checks
that the server creates no report. It checks the running version on restart
because an interrupted emulator start can leave an older last.txt in place.

The Windows app hash above refers to the original checker package. Use the
[latest Windows setup](../companion/BACKUPS.md) for version-aware pairing.
