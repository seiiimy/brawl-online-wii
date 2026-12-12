# Brawl Online Wii setup preview 8

Download **BrawlWiiSetupCheck.exe**. This preview prepares official Project+ 3.2.1 Wii Lite or Full and includes the separate Wii Check 2 timing app. No online game plugin is distributed. The desktop account panel does not sign a console into matchmaking.

For disc or an already configured USB game drive, use Project+ Launcher from the SD through Homebrew Channel. USB mode does not configure cIOS or install games. USB Loader GX and WiiFlow folders are detected and left alone. Launching Project+ through those loaders, USB-only boot and Hackless on hardware are unverified. The optional Hackless choice adds official private files only when missing. Conflicts stop installation. See [Project+ setup](https://projectplusgame.com/download).

SHA-256 `2b22f914c3f5f74fad45f4b3ff80ab4d9190b874e5f76635286322f685a5af55`

## Protect your files

Already paired with Wii Check 2? No SD reinstall needed. Run this EXE on the paired PC and keep Wii Check open when launching the checker from Homebrew Channel. A newer signed checker is offered automatically if bundled. Reporting is optional. The PC must keep the paired network address. The companion itself and game files do not auto-update. Preview 8 refuses to re-pair over a newer installed version marker and avoids rewriting an identical boot.dol.

The Windows executable includes its runtime. No Python setup, admin install or drive formatting. Keep the PC plugged in and let verification finish. Choose a separate blank FAT32 SD for trials if you can.

1. Choose the primary SD root or a clean staging folder. Choose **Add USB or SD backup** for a second FAT32 volume. Only the primary receives files.
2. **Back up before writes** starts on. The app checks both selected drives and finishes both PC copies before any installation. A read error, full disk or changed volume stops setup. To skip, untick the box and confirm explicitly. Use **Back up** to take a copy without installing.
3. Keep the entire `%LOCALAPPDATA%/BrawlWii/Backups` folder private. It contains unencrypted local data, including any pairing files. Each timestamped .bws list refers to the shared files directory. Identical content is stored once. Allow PC space for the unique contents of both cards. This can take minutes or longer on slow readers.
4. **Restore** to an empty FAT32 drive or empty staging folder. Choose the .bws for the desired drive and date. Restoration verifies hashes and refuses to replace differing files. Reuse an empty card to return to an earlier version without deleting newer data. A restore to a populated card only adds missing files.

File backups cover accessible folders and files on the selected volumes, including custom stages. Windows recycling and volume metadata are excluded. This does not back up NAND, console saves outside the selected files, partition tables or Wii U formatted storage. Never format a console drive at a Windows prompt.

## En espa?ol

Elige la SD principal. Para proteger tambi?n un USB FAT32, pulsa **Add USB or SD backup** y selecci?nalo. Deja activado **Back up before writes**. Usa **Back up** para guardar sin instalar. Para recuperar una versi?n anterior, elige una SD vac?a, pulsa **Restore** y selecciona el archivo .bws por fecha y unidad. Conserva la carpeta Backups completa y privada. Nunca formatees una unidad de la consola desde Windows.

## Verification record

The installer ran as a standalone Windows executable and completed the
temporary-folder startup and checker installation test. On this PC, a
combined file backup of the two official 3.2.1 Lite and Full staging
folders took 112 seconds and used 3,846 unique file objects. Restoring
into two separate empty folders reproduced 3,917 files and directories
per edition. Each file hash matched the original. Actual USB and SD
reader speeds will vary. Tests also covered interrupted reads from the
second drive, altered data, conflicting newer files and unsafe paths.

The UI uses one file at a time. During the first copy, expect additional
reads to verify contents. Keep the entire backup folder together.
A backup can contain private pairing information, saves and other
personal files. Do not upload or send the backup folder.
