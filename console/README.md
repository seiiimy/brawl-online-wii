# Brawl Online Wii Check 2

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
