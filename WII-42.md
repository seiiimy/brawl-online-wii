# Wii 42 and Game 6

## Start here

Sign in to Brawl Online on Windows and launch it once. Close the game. On a Wii drive with the signed player installed, use the extracted Windows Link Wii.bat alongside LinkWii.exe. Check the connect code and drive before accepting. Run again to unlink. Keep the drive private because its bo-player.bin contains the game play key. The linker never needs a PC password or launcher session. If using both SD and USB, link the drive selected for Project+ files.

The launcher shows the linked code. Without a link it waits on Play offline. In Online, move between the two choices to refresh the sign-in status. With Friends → Direct 1v1 and With Anyone → Unranked are the implemented paths. Ranked, rooms and 2v2 are incomplete on native Wii.

## Versus and reports

On v41 local Game Set triggered an 852576-byte HOME archive read with only 0x9ada0 bytes left on Network. The Wii player now applies the existing temporary online HOME overlay restriction to local matches too. Normal local pause remains available. The USB driver no longer pulses the slot LED on reads.

Options → Reports → Tester reports enables automatic reporting. Startup uses HTTPS. Gameplay sends numeric scene changes and periodic heartbeats, possible stalls after 15 seconds and best-effort CPU exception registers over HTTP. No account data or free text is included. The ticket expires after 12 hours. The worker retains reports for 30 days. A hard lock, lost network or power loss can prevent uploads. The last checkpoint is useful even without a fault report.

From an authenticated worker checkout run node pull-wii.mjs <private-output-directory> with WRANGLER_JS set to Wrangler's JS entrypoint. Lab records are isolated under test. Ordinary gameplay, stalls and crashes are grouped by kind. Startup reports keep their report- prefix. Keep reports and personal profiles out of Git.
