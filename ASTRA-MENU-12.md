# Seimy and Astra • Preview 12

Use [release 12](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c7)
on crossplay/input-session at 7f1e389. The [earlier handoff](ASTRA-ADDENDUM.md)
still covers backup recovery and receipt lookup. [Crossplay evidence](ASTRA-CROSSPLAY-1212.md)
is from isolated test builds. Keep the suspect card out of use.

## On an already set up, healthy SD

1. From Homebrew Channel open Brawl Online Wii Check. Keep power on.
   After a checker upgrade, exit and open the same app again.
2. Wait for **Wii Check 7** and **Game 3 verified on SD**. Stop on a
   file mismatch. Send a photo of that screen. The checker keeps changed
   files. No reinstall or PC needed for normal upgrades.
3. From Homebrew Channel open **Project+ Launcher** with Brawl on USB.
   Decline the Project+ update. Select **Play**. Both official Wii 3.2.1
   packages contain a 3.2 label in Project+/info.xml. Don't change that
   file, enable Wiimmfi or launch the base game through a different loader.
4. Expect **WITH FRIENDS** and **WITH ANYONE**. If Wiimmfi appears, choose
   No and send photos of the checker and launcher. Include launch method,
   last action, time and receipt if available. Never send keys or SD backups.
   The goal of this build is to test the menu and stability. Public play
   is not available.

![Successful update](evidence/preview12/verified.png)
![Expected game menu](evidence/preview12/online.png)
![Example of a missing or changed file](evidence/preview12/changed.png)

## Engineering evidence

An anonymous December 12 23:53 UTC report had checker 5, game marker 0,
120 checks and no timing failures. It cannot identify a player or prove
which plugin ran. A checker upgrade returns before fetching the game.
Skipping the second launch can leave the standard Project+ menu. A failure
previously starting with “Game check unavailable” could also produce a
misleading launch instruction. The checker now checks the actual REL
against its signed receipt and separately hashes the HUD, training, main
menu PAC and menu REL. A missing or custom resource stops the game update.
No changes to Project+ files other than the managed plugin.

Seimy reported the HUD returned before the exception. Her photo showed
SRR0 0x80573f70, DAR 0x41. The 3.2.1 RSBE01.GCT at base 0x80566528
has a ReadSoundInfo hook at offset 0xd8d8 (CSE.asm, hook 0x801c7d00).
The instruction at offset 0xda48 loads from r12+0x40, consistent with
r12=1. Game 3 checks the hook header and instruction sequence in memory
before extending its zero check to low sentinel values. Normal pointers
retain the original path. Look for “CSE scene guard active” in Dolphin.
Both the guard and 100 hook thunks loaded and the correct menu appeared.
The reporter's precise crash sequence has not been reproduced. This
does not establish the cause of the separate launcher update crash.

The live 6 to 7 then 2 to 3 upgrade on a disposable Dolphin SD matched
both signed payloads byte for byte. A missing training file stopped the
checker in a separate trial. Forty Windows tests and packaged setup smoke
passed. The authenticated companion room list matched two fresh local
accounts against GET /v1/rooms (empty server). A populated fixture tested
refresh, display and closing. Counts require sign-in. No token goes to
the Wii checker. The Mac ZIP is unchanged and updates from checker 5.

## Remaining work

The companion room list is read-only. Signed-in Wii presence, room joins,
live remote cursors, public Direct and Unranked, chat and the complete
mode flow still require the production session described in the crossplay
handoff. Keep Ranked disabled. Use the existing upstream room and cursor
code with authenticated peers. Do not simulate other people. No automatic
gameplay dumps yet. Staging identities stay out of releases.
