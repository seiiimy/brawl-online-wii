# Claude handoff for Brawl Online Wii on a Mac

Brawl Online by sarahkittyy
Wii port by Hero88go and Seimy

## Already set up? Start on the Wii

Use your **one existing card**. Leave it in the Wii. Open Homebrew Channel >
Brawl Online Wii Check with internet. After an update, exit and reopen it.
Skip Play and Update in Project+. Those buttons do not update Wii Check.
If you see an exception screen, press RESET once and return to Homebrew.
Use the version shown inside Wii Check, since Homebrew may show an older label.
Look for **Wii Check 10** and **Plugin 3 verified**.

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

1. Back up your existing card to your Mac and verify the copy. Leave Melee,
   apps, custom content and saves intact. Allow 9 GB free on the Mac in
   addition to the backup and 9 GB on the card. Stop on read errors.
2. If you already have split US Brawl files, keep them together. Otherwise
   open **Prepare Brawl ISO.command** from the extracted ZIP. Choose your
   own full US Brawl ISO, RVZ or a matching WBFS part on your Mac.
   RVZ needs dolphin-tool. If unavailable, use Dolphin > right-click the
   game > Convert File > ISO. Keep the original. Allow 18 GB of temporary
   Mac space for automatic Dolphin conversion. The helper uses Dolphin
   scrubbing when available with enough space, then omits zero blocks.
   Existing WBFS sets are checked for size, ID and part order only. It requires Python 3.8+ and Finder.
   It creates and verifies a new folder on the Mac. It never edits the ISO.
3. Open the card's wbfs folder (create it if missing). Copy only the **new
   RSBE01 folder** there. If RSBE01 or another Brawl copy already exists,
   stop and compare the files first. No Replace or Merge. Verify all parts
   against the originals before ejecting. Expected paths start at
   wbfs/RSBE01/RSBE01.wbfs and continue with RSBE01.wbf1, .wbf2 and so on. Copy all parts.
4. Safely eject and use the Wii steps above. Normal Wii updates need no Mac.

## Paste into Claude with this ZIP

I have one FAT32 SD with existing Melee and Project+ files. First tell me
whether the Wii-only steps above apply. If needed, verify my backup, check
the selected volume, free space, Brawl ID and split set. Use brawl_sd.py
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
