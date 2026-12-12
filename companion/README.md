# Project+ Wii card setup preview

Brawl Online by Sarahkittyy. Wii development by Seimy.

Use [BrawlWiiSetup.exe](https://github.com/seiiimy/brawl-online-wii/releases/tag/pplus-setup-preview-2) on Windows or run `py -3.12 companion.py`.
The app installs the official Project+ 3.2.1 Wii base. The network plugin
is still under test and is excluded. This download contains no game data.

1. Choose the root of a FAT32 SD card or a clean folder for staging.
   Copy the contents of a staging folder to the card root when ready.
   Keep the desktop Netplay image separate.
2. Pick Lite or Full. If you already downloaded the official 3.2.1 Wii
   archive, choose Use existing ZIP. The app selects the edition by size,
   then verifies its SHA-256 before installing. For the Homebrew Channel use Disc or USB.
   Both use the same official Project+ Launcher. Select Hackless only
   to include the separate private directory for disc loading.
3. Choose Install missing files. The first download is about 1.6 or 1.8 GB.
   Leave roughly 2.3 GB free on the card. Interrupted downloads can resume.
   The cache is under %LOCALAPPDATA%/BrawlWii/downloads.
4. Choose Verify files after copying. A conflict stops installation.
   Use a fresh folder if switching editions. The checker verifies release
   files only. Extra custom files may affect compatibility.
5. Safely eject. For Homebrew Channel, insert your US Brawl disc or connect
   your already configured USB game drive and start Project+ Launcher.
   For alternate launch requirements see [Project+](https://projectplusgame.com/).
   Setup never formats media, installs system software or configures a USB drive.

CLI from this directory uses a separate cache by default. Omit --install
for verification only. Use --hackless to include the optional private files.

    py -3.12 card.py E:/ --edition Lite --install
    py -3.12 card.py E:/ --edition Lite
    py -3.12 test_card.py

Build locally with Python 3.12 and PyInstaller 6.22.3.

    py -3.12 -m PyInstaller --onefile --windowed --name BrawlWiiSetup companion.py
    dist\BrawlWiiSetup.exe --smoke

Both SHA-256 pinned archives were installed into separate local folders
with optional files enabled. Each wrote 3716 files and verified zero missing.
Actual disc, USB and hackless console boots remain untested.
