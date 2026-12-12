# Claude handoff for Brawl Online Wii on a Mac

Brawl Online by sarahkittyy
Wii port by Hero88go and Seimy

## Paste this into Claude with the ZIP

Help me set up the attached BrawlWii-Mac-Manual.zip for a Wii on a Mac. Use a NEW EMPTY spare FAT32 SD only. Leave my Melee SD and Brawl USB untouched. Do not erase, format, repair, delete, overwrite or merge any existing card. Work in a new folder on the Mac first. Read this file and inspect the script before running it. Confirm the target and free space with me before copying. If any directory entry is unreadable or any hash differs, stop and preserve the originals. Verify copied files before ejecting. I want the direct automatic updater and no permanent Mac process.

## Choose one setup method

1. Optional Mac helper. Extract the ZIP onto the Mac. Inspect Prepare Wii SD.command. It uses the Mac's curl, shasum and unzip to verify the official Wii Lite 3.2.1 download, then opens a new local folder in Finder. It never selects a drive or writes to a card. Allow about 6 GB on the Mac. If macOS blocks it, use the manual method. Do not turn off Gatekeeper.
2. Manual. Download [official Project+ 3.2.1 Wii Lite](https://github.com/Project-Plus-Development-Team/PPlusReleases/releases/download/v3.2.1/Project+.v3.2.1.Wii.Lite.zip). SHA-256 1691cc998b1244604e9ff3b0d82ac07111d6e388ffcc618e58d788b7be5012df. Extract into a new Mac folder. From the archive's Wii Lite folder keep apps and Project+ together. Add only the supplied SD/apps/brawl-wii-check folder inside the staged apps folder. Do not replace apps/project+ or copy the private folder. Neither method needs Windows, Python or a GitHub sign-in.

## Copy once

Use a healthy, empty spare FAT32 SD. A full backup must precede any changes to an existing drive. This guide never targets a populated drive. Keep the existing USB and Melee setup separate. Copy the two staged folders apps and Project+ to the root, without an extra parent. Confirm these paths and SHA-256 values on the actual card.

- apps/brawl-wii-check/boot.dol 96697299af869928f5a4f3ccf39f6cd64aca715d642f5e28910c8b1ef891668e
- apps/project+/boot.dol ccf42b99dc2d25b7b18886c3843441c4a8fed227244cc0e2860ccdd0874d4e08
- apps/project+/loader.dol 2e03afac0c83289660f6d3c25ba32b1fc0c1c83aadaf378e3b88a182d74e9edd
- Project+/RSBE01.GCT bd3ecff31f6e44e94d191dd8d6e4ea8c15736234f038872b60bdf7c81dbfe525

Safely eject. Insert the SD and leave the existing Brawl USB in place. Both disc and USB use Project+ Launcher. Do not change cIOS or loader settings. Actual hardware boot from USB is still unverified.

## Each time on Wii

Connect the Wii to the Internet and check its clock. In Homebrew Channel start **Brawl Online Wii Check** before Project+. It downloads signed Wii releases itself. If it updates itself, exit and reopen once. Wait for the game installation or current version message. Exit with HOME or START, then open **Project+ Launcher**. Keep the power on and card inserted during writes. The Mac can be off. Opening Project+ alone skips updates.

This tests updates and plugin loading. It does not deliver working production login, matchmaking or player chat. No Ranked. No public claims of hardware compatibility. If there is an error take a photo. Do not format or keep retrying writes on suspect media.

Reports default off. B opens options. A toggles automatic numeric reports on each Wii Check launch. 1 on Wii Remote or X on GameCube flags a game problem once. These send version numbers, timing check counts and reason to the project's service for 30 days. Share the receipt and a description with Walter. No chat, login or automatic game crash dump is included. A freeze needs a photo if available. After a reboot open Wii Check again to flag it. Do not share credentials, the card or backups.
