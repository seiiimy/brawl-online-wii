## Windows guided setup

1. Choose USB or disc, then check the SD drive letter. Use Lite for a new card or match the installed edition for a repair.
2. **Back up SD to this PC first** starts on for each card. Clear it to skip the PC copy for this installation or repair. The warning defaults to Cancel. Changing cards or refreshing the list turns backup back on.
3. Select **Install and pair** or **Repair missing files only**. Review the card, edition and backup choice. A failed backup stops the operation. Skipping it leaves volume and file checks in place. Wait for the safe eject message.

**Open backups** opens existing copies. **More options** has separate manual backup controls. Already paired? Open Wii Check directly on the console for updates.

## Historical release notes

**[Preview 11 recovery, direct Wii updates and current handoff](../ASTRA-ADDENDUM.md)** | [Download](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g2-c6)

The current guide supersedes older setup instructions below.

# Project+ Wii card setup preview

Brawl Online by Sarahkittyy. Wii development by Seimy.

See [Backup and restore](BACKUPS.md). Use [BrawlWiiSetupCheck.exe](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g2-c4) on Windows or run `py -3.12 companion.py`.
The app prepares the official Project+ 3.2.1 Wii base. Preview 10 also bundles
an [optional signed game module](../UPDATES.md) for boot testing on a backed-up
card. Keep the Wii Check panel open while launching Wii Check. The base install
alone leaves plugins untouched. Public crossplay is unfinished.

1. Insert the FAT32 SD card and choose Find SD card. Check the drive
   letter and free space. Windows may also list other removable drives.
   When more than one is available, select the correct one. If your reader
   is missing, use Choose folder to pick the root or a clean staging folder.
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
5. If the drive changes, reselect the card. The app checks the Windows
   volume before starting, periodically while copying and before writing
   boot.dol. Keep the card connected until verification finishes.
6. Safely eject. For Homebrew Channel, insert your US Brawl disc or connect
   your already configured USB game drive and start Project+ Launcher.
   For alternate launch requirements see [Project+](https://projectplusgame.com/).
   Setup never formats media, installs system software or configures a USB drive.

## Recent game scores

On sign-in and Refresh, the companion shows up to five Direct and
Unranked matches from the newest history page. The W and L counts
sum the reported games in those rows for the signed-in account. They
exclude Ranked and rooms. A 0-0 result adds no games. The Wii label
comes from the match report. Signing out clears these results.

## Friends and Direct

After signing in, choose Friends. Use the full connect code, including
the number, to send a request. Select an incoming request to accept or
decline. Refresh friends to see responses. Declines are private. Select a
friend and choose Copy Direct code to use their code in Brawl Online.
Copying a code does not start a search or send an invitation. The desktop
client or test fixture still handles the Direct match.

## Account preview in this branch

The companion includes the desktop account and Friends screens. The app is a community port of Sarahkittyy's
Brawl Online, with the Wii port by Hero88go and Seimy. The Account window uses
brawlonline.net over HTTPS. Local testing used only the temporary server.

1. Choose Account. Sign in or create an account. New accounts need an
   email link. Follow it and choose Refresh.
2. If prompted, pick two to four letters for your connect code. The
   service assigns a number. Existing codes stay unchanged.
3. In the development build, choose Link Wii and select the root of your
   personal Wii SD card. Keep backup enabled. Eject safely after confirmation.
   Game 3 cannot use this link. Wait for a signed player build before linking.

The profile in `Project+/pf/plugins/bo-player.bin` contains a reusable
game key in plain text. Anyone with the card can use that key. Never send
the profile, a whole card image or the plugins folder to support. Companion
snapshots exclude the profile. The card does not receive your password or
desktop session token. Sign out ends the desktop session when the service
is reachable. Use Unlink Wii to remove the local profile before sharing the
card. This does not revoke copies.

Recent Direct and Unranked scores load after sign-in. Choose Refresh for
new results. A Wii badge requires server support.

The account screen does not use an existing launcher session or read a
user profile from disk. To test the UI against staging, set BO_COMPANION_DIR
to this directory's absolute path and run the patched upstream PPOnline
tests/test_wii_staging.py with --companion-test. Add --check-companion to
a mixed --new-accounts --full-set --stream run to verify both history views.
Keep test accounts isolated from the live service.

## Command line

CLI from this directory uses a separate cache by default. Omit --install
for verification only. Use --hackless to include the optional private files.

    py -3.12 card.py E:/ --edition Lite --install
    py -3.12 card.py E:/ --edition Lite
    py -3.12 test_card.py

Build locally with Python 3.12 and PyInstaller 6.22.3.

The signed Wii Check files must already be present under console/build.
The packaged app checks the combined digest of the signature and executable.
The Wii checker verifies the signature before accepting an update.
Keep signing credentials outside the source tree.

    py -3.12 -m PyInstaller --add-data "logo.png:." --add-data "game.bwg:." --add-data "NOTICES.txt:." --onefile --windowed --name BrawlWiiSetupCheck --add-data "../console/build/boot.dol:console/build" --add-data "../console/build/boot.sig:console/build" --add-data "../console/build/mbedtls-LICENSE.txt:console/build" companion.py
    dist\BrawlWiiSetupCheck.exe --smoke

Both SHA-256 pinned archives were installed into separate local folders
with optional files enabled. Each wrote 3716 files and verified zero missing.
Actual disc, USB and hackless console boots remain untested.
