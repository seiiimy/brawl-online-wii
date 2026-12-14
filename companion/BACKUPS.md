## Windows guided setup

1. Choose USB or disc, then check the SD drive letter. Use Lite for a new card or match the installed edition for a repair.
2. **Back up SD to this PC first** starts on for each card. Clear it to skip the PC copy for this installation or repair. The warning defaults to Cancel. Changing cards or refreshing the list turns backup back on.
3. Select **Install and pair** or **Repair missing files only**. Review the card, edition and backup choice. A failed backup stops the operation. Skipping it leaves volume and file checks in place. Wait for the safe eject message.

**Open backups** opens existing copies. **More options** has separate manual backup controls. Already paired? Open Wii Check directly on the console for updates.

## Historical release notes

**[Preview 11 recovery, direct Wii updates and current handoff](../ASTRA-ADDENDUM.md)** | [Download](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g2-c6)

The current guide supersedes older setup instructions below.

# Brawl Online Wii setup preview 10

Brawl Online by sarahkittyy
Wii port by Hero88go and Seimy

Download **BrawlWiiSetupCheck.exe**. Let any old backup finish and close
the previous app. The game stays on USB. This release updates Windows
setup and Wii Check. Game 2 is unchanged. Public play and Wii chat are
unfinished. Test with a backed-up card.

- **Already paired** keeps the SD and USB in the Wii. Use the same PC and address.
- **First setup** selects Brawl is on USB or disc, then the FAT32 SD and
  **Install and pair**. Wait for safe ejection. New cards get the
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

## Protect your files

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
