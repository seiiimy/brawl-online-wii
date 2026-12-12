# Wii setup preview 9 for Project+ 3.2.1

Experimental game module updates for backed-up Wii test cards. The updated
module boots in Dolphin. Production account handoff and public crossplay
are unfinished. Do not use Ranked. No Wii U files are included.

1. Run **BrawlWiiSetupCheck.exe** on Windows. Open **Wii Check** and enable
   **Receive experimental Wii game updates** once on your paired PC. This
   applies to compatible cards paired to that PC. Use a dedicated test card.
2. Already paired with Wii Check 2? Leave the SD in the Wii. Otherwise select
   the SD root, keep backups enabled and install or pair Wii Check once.
   The card needs the official Project+ Wii 3.2.1 disc launcher and codeset.
3. Leave the panel open on the same home network. Launch Wii Check in
   Homebrew Channel. If it updates itself, exit and open it again. Wait for
   the game module result, then exit and launch Project+. Keep power on
   and the card inserted throughout installation.
4. The Windows app includes game 2 and checker 3. Future signed builds are
   checked every ten minutes while the panel is open using GitHub CLI
   signed into an account with read access to the private repository.
   Without access, place signed game.bwg and checker.bwc beside the EXE or
   use a newer companion. There is no SD reinstall for these updates.
   Timing reports are optional and stay on the paired PC. Share only last.txt.

Brawl Online by Sarahkittyy. Wii adaptation by Seimy and contributors.
See NOTICES.txt for licensing and credits. No Nintendo or Project+ game data.

## SHA-256

- BrawlWiiSetupCheck.exe 535d3e68e8d5084c63d475ecc412a2cae072d0b8b9d988ece8b9272f04a886cc
- game.bwg 3606c1357e3f9909cc94b13347b0cb35f1613b786e0dedb5de51b912a7249151
- checker.bwc 026f914de9dcb65b9f6c06f604d1751802c7c8402c4abb5ebb2357c694e7a627
- NOTICES.txt b71bb5df5bb1d167fd8080bb44940a6e13a4912a839df556611ea1369d46cb8d

## Maintainers

Each launch checks the paired PC before you open Project+. There is no
background service on the console. The Windows EXE is never self-replaced.
The checker only writes the fixed PPOnline.rel path after checking launcher
and GCT hashes and excluding NETPLAY.GCT and bo-test.bin. An unrecognized
or modified existing REL stops the install. Keep the signed receipt game.bwg
in the checker folder. prior.bin contains the previous plugin after an
upgrade. Use the original full backup to restore a test card. FAT32 changes
are not power-loss atomic.

For a new release run the compatibility check from this repo on Windows.

    py -3.12 companion/publish_wii.py PATH_TO_SARAH_CLONE

This uses a disposable index and checks all four patches. Review changes to
game, launcher, server or rollback code before advancing BASE. Build from
the tested upstream commit with wii-native.patch and WII_NATIVE=1, with
WII_STAGING unset. Use controlled Direct and Unranked runs for compatibility.
Only the trusted signing PC holds the nonexportable key. Never sign staging
fixtures or reuse a version for different bytes. Sign game and checker
separately with console/sign.ps1 -Game ABSOLUTE_REL_PATH -Version N or
console/sign.ps1 -Version N for console/build/boot.dol. The game package
is REL_PATH.bwg. A checker package is BWC1, big-endian uint32 version,
64-byte signature, then boot.dol. Update the bundled checker pin in
console_check.py after signing. Package the signed game.bwg and NOTICES.txt
with the Windows app. Run its --smoke and the disposable image checks.

    py -3.12 companion/verify_game_update.py CLEAN_RAW OLD_BWG NEW_BWG NEW_OUTPUT --live-feed
    py -3.12 companion/publish_wii.py PATH_TO_SARAH_CLONE --release VERIFIED_DIRECTORY

With --live-feed the upgrade step requires a matching signed package from
the private release. Omit the flag before publication to validate the new
candidate from local files. Keep the checker panel closed while the test
runs so the temporary server can use TCP 43281 on the test PC.

The directory contains game.bwg, checker.bwc, NOTICES.txt, notes.md with
all four SHA-256 values and dist/BrawlWiiSetupCheck.exe. The release command
pushes the clean branch and creates a private wii-321- release. Ordinary
source pushes never install executable files. The client verifies P-256
signatures on Windows and Wii under separate product identifiers. Keep
private testing output out of Git because it contains pairing data.

## Verification

[Four game boots](companion/game-update-results.json) used a disposable
stock Wii Lite image. First install, invalid signature rejection, upgrade
with backup and downgrade refusal passed. A second run with --live-feed
retrieved game 2 from the private GitHub release through the companion
without a bundled or cached source. Both runs produced identical version,
pairing and installed SHA-256 records across all four boots. The updated image was copied
without REL injection for wii_disc_boot.py --installed --press. Stock
Dolphin loaded the 405536-byte PPOnline plugin with 100 hook thunks.
disc_evidence.boot_matches returned true. The strict boot still returned
failure for 120 warnings identical to the untouched launcher before plugin
load. [Five checker boots](companion/checker3-results.json) verified the
2 to 3 transition and restart. This does not establish retail console
behavior or successful matchmaking against Sarah's newest desktop build.
