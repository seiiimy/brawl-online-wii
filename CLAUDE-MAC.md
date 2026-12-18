# Claude handoff for Brawl Online Wii on a Mac

Brawl Online by sarahkittyy
Wii port by Hero88go and Seimy

## First time

1. Open **Prepare Wii SD.command** for the Wii files. If you only need a game copy, open **Prepare Brawl.command** instead.
2. Back up the existing card. Copy missing folders only. Leave working USB games in place.
3. Open Homebrew Channel > Brawl Online Wii Check and reopen after each update.

## Already set up? Start on the Wii

Use your **one existing card**. Leave it in the Wii. Open Homebrew Channel >
Brawl Online Wii Check with internet. After an update, exit and reopen it.
Skip Play and Update in Project+. Those buttons do not update Wii Check.
If you see an exception screen, press RESET once and return to Homebrew.
Use the version shown inside Wii Check, since Homebrew may show an older label.
Look for **Wii Check 12 or newer** and **Plugin 3 verified**.
Press minus on Wii Remote or L on GameCube for Check now.

To protect the stock Project+ launcher, press **+ on Wii Remote or Z on
GameCube** when offered, then **A** to back up and replace the launcher.
B cancels. Wait for **Update protected**. Update in the repaired launcher
exits to Homebrew instead of starting the legacy updater. Wii Check remains
the app for signed updates. Custom launchers are skipped.

If it offers **A: Add Brawl SD Test**, remove any disc and press A.
Wait until the screen says **Homebrew Channel > Brawl SD Test**.
Press HOME or START. Open that new app from Homebrew Channel.
If it already exists, just open it. The normal Project+ Launcher only
offers USB or disc. The SD path is experimental. If the new app returns
to Homebrew, loads regular Brawl, asks to format or shows Wiimmfi, stop.
Send the last screen and Wii Check screen to Walter. Never format or
replace anything. This is a boot test, public matchmaking is unfinished.

Wii Check also recognizes a complete US raw image split into sector-aligned
files under wbfs/RSBE01/ named RSBE01.iso, RSBE01.is1, RSBE01.is2 and so on.
It checks the ID and total size, not the contents of every sector.
Leave any working split set in place.

## Only if Wii Check reports missing or incomplete media

A full dual-layer ISO cannot fit as one FAT32 file. If the parts are missing,
use your Mac and your complete original image. A filename ending in .iso
does not prove a complete dump. Do not rename it to .wbfs.

1. Leave the card in the Wii while preparing the game on your Mac.
   Unzip the companion. Open **Prepare Brawl.command**. Select your own
   US Brawl .nkit.iso, .nkit.gcz, ISO, RVZ or WBFS. Do not rename it.
   Allow 10 GB free on the Mac. Requires Python 3.8+ and internet on first use.
2. Wait for Finder to open the new wbfs folder. The companion checks for
   signed game-preparation updates and verifies the NKit converter download.
   The game stays local. Keep the original. Compact WBFS discards padding.
   Some NKit images need matching recovery data. If conversion fails, restore
   from your original dump or use the matching NKit recovery files locally.
3. Check the displayed game size against free space. A tested Rev 2 copy was
   7.83 GB plus about 1.80 GB for Lite. An 8 GB card cannot hold both.
   If space is tight, keep Project+ on SD and use USB for the game.
4. Only when the Wii needs new game files, back up your existing card or USB
   to the Mac and verify it. Copy the new RSBE01 folder into wbfs only when
   no Brawl copy exists. Keep every .wbf part. Never format, replace or merge.
   Verify the copy and safely eject. Keep Melee and all other files intact.

## Paste into Claude with this ZIP

I have one FAT32 SD with existing Melee and Project+ files. First tell me
whether the Wii-only steps above apply. If needed, verify my backup, check
the selected volume, free space, Brawl ID and split set. Use Prepare Brawl.command
on my Mac only for a full US Brawl ISO. Compare SHA-256 for every copied
part. Do not format, delete, rename, replace or merge existing files. Do
not send my image or personal files anywhere. Stop on conflicts or errors.

## Only for a card missing both Project+ and Wii Check

The optional Prepare Wii SD.command stages the official Lite release in
a new Mac folder. For manual setup extract the official Wii Lite 3.2.1
archive on your Mac. After backup, copy only missing Project+, apps/project+
and SD/apps/brawl-wii-check directories into their corresponding card
locations. The last folder goes inside apps on the card. Never replace apps.
Do not reinstall over custom files. The bundled checker starts at 5 and
updates itself when opened online. Reopen once after the update.

Reports default off. B opens options. A toggles automatic numeric reports on each Wii Check launch. 1 on Wii Remote or X on GameCube flags a game problem once. These send version numbers, timing check counts and reason to the project's service for 30 days. Share the receipt and a description with Walter. No chat, login or automatic game crash dump is included. A freeze needs a photo if available. After a reboot open Wii Check again to flag it. Do not share credentials, the card or backups.
