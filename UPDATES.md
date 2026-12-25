[Wii Check 16](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c16) · [Handoff para Hero](HERO-HANDOFF.md) · [USB Play](USB-PLAY-CHECK.md)

Abre **Homebrew Channel → Brawl Online Wii Check** con internet. Deja conectados la SD y el USB. Si pide reiniciar, sal con HOME o START y vuelve a abrir la aplicación. Usa − o L para repetir la consulta. Check 16 actualiza el menú, el progreso de descarga y la ficha de Homebrew. La pantalla negra de Project+ sigue en investigación.

## 4 MiB launcher migration

The Wii accepts one signed payload of up to 4,194,304 bytes, including the
64-byte signature. Both app and game files have a 4,194,240-byte maximum.
The 8-byte product/version header belongs to the release file. The network
response instead uses a 20-byte header and a 32-byte authenticator.

Deploy the compatible Worker before publishing the launcher. Confirm the
existing Wii and game versions are unchanged. The first signed launcher
must fit the installed 1 MiB receiver. The normal size-optimized build
includes the larger buffer in uninitialized memory. The launcher restarts
after installation and can then request a full-size update. The standalone
USB test preview disables updates and must never be published as the launcher.

Old consoles use BWU1 and BWG2. The service retains the latest compatible
small app and game for these clients. The original pre-11 migration and
BWG1 game stay in place. New consoles request BWU2 and BWG3. The service
stores large packages in one transaction and returns one signed download.
The PC companion also keeps a verified small update when its cache advances.

Run the Worker tests from worker with Node 22.13 or newer.

```
node test_publish.mjs
node test_worker.mjs
node test_large_updates.mjs
```

The last test uses an in-memory database and temporary signing identity.
It optionally accepts two additional paths for a local v41 launcher and
a larger DOL. It checks the bytes returned to the old and new receivers.
Run console/run_download_ui.py, console/run_self_update.py and
console/run_recovery.py to exercise the host-side Wii code.

## Following the PC client

Game 7 is built from brawlonline.net commit 9e3d7a67 (PC 0.2.63) with wii-native.patch.
The matchmaking server refuses a client older than the oldest published PC feed that has
reached its version. Game 6 reported 0.2.59, so it fell behind when every feed reached 0.2.63.
After each PC release merge game-code, set the version in wii/player.cpp, play Direct and
Unranked against that PC client, then replace gameplay/PPOnline.rel. Never raise the version
without the merge and the matches.

Game 8 is Game 7 with source/wii/unpack.cpp. Brawl moves a compressed costume through a block of
its own size in the Network heap, where the plugin lives on a Wii. 78 of Project+ 3.2.1's 854
costumes (Sheik's first one, Samus 9) did not fit, and the game stopped on the loading screen
whichever player had picked one. The block now comes from an idle heap when there is no room.
Tested with Samus 9 and Sheik on both sides: 8 full games, Direct and Unranked with rematches,
0 desyncs. gameplay/upstream.json names the PC commit the game is built from.

Game 9 follows PC 0.2.64 (76cd2fda). What that release changes for a console is Ranked's badges,
and Ranked is refused on Wii: their drawing is left out (WII_NATIVE in room_bar.cpp and
sss_portraits.cpp), and build.sh writes empty 4x4 badges instead of 87 KB. room_bar.o had been
built without optimization and is now -Oz. The plugin asks 583,356 bytes of the Network heap
(Game 8: 591,253): what it leaves there is for costumes and the match.

Game 10 plays the buttons held while a match loads (the PC's "hold", "holds" and "holds_until").
Before, the Wii refused the host's start message when a button was held, and a PC host on a Wii
controller always sends its controller type in the same field, so those matches never started.
Tested against PC 0.2.64 with every frame's state compared on both sides: 10 games, 11,345
frames, 0 different (held button on the PC, on the Wii, none, Unranked, PC on a Classic Controller).

Game 11 adds rooms for two players (Create Room, Join Room), chat and quick chat, and real rollback.

- The plugin file carries three more code blocks beside the plugin (wii/block.h, tools/gamecode/reltool.py
  pack). Chat and rooms are loaded once on the main menu into the Sound heap, which keeps about 740 KB
  free and never moves. Rollback is loaded for each match into an idle fighter's heap and given back.
  A block that does not fit or does not match its checksum is left out: the rest works without it.
- Rollback: pages of the game's state are read only until their first store, which keeps a copy. Up to
  seven frames are played on guesses, as on the PC. The depth follows the time a frame costs on this
  console; one that is too slow waits for both inputs, as Game 10 does. It tests the processor's traps
  once per session. An empty file Project+/pf/plugins/bo-norb.bin switches it off.
- Both sides exchange a checksum of every confirmed frame and compare it.
- A match that waits for both inputs now also waits for files, sounds and songs that are still being
  read, as the PC client does. Without that, a change of Zelda or Sheik could come some frames later on
  the Wii than on the PC: a desync that Game 10 and earlier could not notice.
- Chat's identity key is Project+/pf/plugins/bo-chat.bin. Link Wii and the launcher make it once.
- Ranked, 2V2 and rooms with three or four players are still refused with a line.

Tested on this build against the PC 0.2.64 client, every confirmed frame compared on both sides, 0
different: 45 room games (sets of 3 and 5, changed rules, kick, rejoin, dropped connection, sit out, quits,
chat), 31 Direct and Unranked games with rollback and 16 without it, with 14 pairs of characters at 0, 100
and 200 ms and up to 3 % loss. All of it ran in Dolphin: a real console's speed, and its traps under load,
are still to be confirmed. A tie that goes to sudden death never came up in a test.


Launcher v50 fixes a crash on a real Wii right after opening it ("Exception (DSI)", reported by Seimy on
v48). To add the Wii Menu channel the launcher looks through IOS's memory, and it dropped the processor's
cache for everything from 0x93400000 up first. Our own USB and Bluetooth heaps are in there (0x935E0000 to
0x93600000 with IOS 58): what they had only in the cache was lost, and the next Wii Remote packet stopped
the console. It now starts where IOS begins and writes the cache back. The channel's starter program had
the same routine, so the channel gets internal version 2; it looks the same and is replaced by itself.
Dolphin shows this only with Enable Write-Back Cache (AccurateCPUCache).

Launcher v51 fixes a second crash on a real Wii right after an update (red "Exception (DSI)" screen on
v50, Seimy): the Wii Remote's Bluetooth handling read a damaged record (`__wpad_eventCB`). Both crashes
came on the first start after an update, the one that adds the Wii Menu channel while the Wii Remote stack
was already running. The launcher now adds the channel before it starts the Wii Remote (a GameCube
controller can still skip the opening), and writes its one-byte IOS patches through uncached memory, as
Melee's launcher does, instead of writing back a whole cache line. Checked in Dolphin: the channel is
replaced (1 to 2) with no memory fault, also with Enable Write-Back Cache and the Wii Remote pressing
buttons during the install; the Wii Menu tile and a start from USB without SD work; the Wii Remote
works on the launcher afterwards. A real Wii is the final check.

Game 12 adds every PC mode except Ranked: rooms for 3 and 4 players, team battles with the PC's team rules, best-of sets
in teams, and 2V2 (alone or with a partner's party code), against PC 0.2.64.

- Rollback with 3 and 4 players. With 3 players the depth follows what a frame costs, as in 1v1. With 4, or with somebody
  in port 4, there is no idle fighter heap, so the Wii goes at most 1 frame ahead (the PC goes up to 7) and then waits
  for inputs. At a high ping a 4 player match therefore waits more often on the Wii than on the PC.
- The 3 and 4 player frame cost no longer counts the wait for the screen as work. Counted, one frame that ended just
  after a refresh switched rollback off for the rest of the match.
- Portraits: the room and 2V2 screens stopped the Wii after a game (0x8018CC08), with the Wii in slot 3 or in 2V2.
- Early inputs ("input suggestions" on PC), both ways. An empty file Project+/pf/plugins/bo-nosg.bin switches them off.
- Pressing A on an online mode without an account opens a sign-in screen in the game.
- After a player drops out of 2V2 the Wii searches again by itself. A stock PC client goes back to character select.
- Ranked is still refused with a line.

Launcher v52 adds **Sign in** on the Wii itself, without a PC: an on-screen keyboard for the Wii Remote, the GameCube
controller or a USB keyboard. It uses the PC launcher's own requests over HTTPS with the server's certificate checked. The
password and the session token are wiped from memory after use and never written to the card. Options > Account signs out.

It also corrects how the Wii Menu channel is added. A Wii repeats an uncached write smaller than 32 bits over the whole
word, so v51's one-byte patch wiped an IOS instruction (in memory only, gone at the next IOS start) and the title was
refused. The patch now writes a whole aligned word and counts only what reads back.

As on the PC client, the matchmaking server is given the account's play key without encryption (its protocol has no
encrypted login yet). It is not the password; changing the password on Brawl Online replaces the key.


## Historical setup notes

For current publication follow [AGENTS.md](AGENTS.md). The downloads and manual signing notes below refer to earlier releases.

# Brawl Online Wii setup preview 10

Brawl Online by sarahkittyy
Wii port by Hero88go and Seimy

Download **BrawlWiiSetupCheck.exe**. Let any old backup finish and close
the previous app. The game stays on USB. This release updates Windows
setup and Wii Check. Game 2 is unchanged. Public play and Wii chat are
unfinished. Test with a backed-up card.

- **Already paired** keeps the SD and USB in the Wii. Use the same PC and address.
- **First setup** selects Brawl is on USB or disc, then the FAT32 SD and
  **Back up, install and pair**. Wait for safe ejection. New cards get the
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

## SHA-256

- BrawlWiiSetupCheck.exe 78c0854e6740ea8a80c8658388baf1608fc9dcdca441b5b24e52a080b329baf8
- game.bwg 3606c1357e3f9909cc94b13347b0cb35f1613b786e0dedb5de51b912a7249151
- checker.bwc f31907a9afdaac4491ee98c8cad7f56977505ba152bfee020ef1362e6b3f5c1c
- NOTICES.txt b48603a6979ee52474e1c0f339ee42abab19f7c60c3fc990a01969f0817e1e68

## Preview 10 verification

Windows smoke and 35 unit tests passed. Both official archives were installed
in temporary directories with simulated card selection, then a compatible
customized setup was reused without another download. No hardware USB test.
A local PC comparison with 1200 unique 8196-byte files took 16.38 seconds
before and 2.20 seconds after, yielding identical snapshot manifests. The
backup reads small files once and uses up to three PC writers with a bounded
queue and read-back checks. Large files still use the streaming path.
[The combined update](companion/checker4-results.json) ran from checker 3
to 4 on a disposable FAT32 Project+ image in Dolphin. Both timing reports
arrived. The installed game module matched game 2 byte for byte.

The logo is from sarahkittyy/brawlonline.net launcher/src/renderer/app/shell/images/logo.png.
See companion/LAUNCHER-NOTICE.txt and LAUNCHER-LICENSE.txt. Generate the UI
assets with console/ui_assets.ps1 before running console/build.sh. Package
companion/logo.png at the root alongside game.bwg and the combined notices.
Use the console build directory for signed checker assets as before.

## Game 13 and launcher v53: Wii U GameCube adapter, PC 0.2.65

GameCube controllers on the Wii U's USB adapter (WUP-028) work in the launcher and in the game, up to four with
rumble. The game's own PADRead is followed by the adapter's ports where the console has no controller, so Brawl,
Project+'s codes and online play see an ordinary GameCube controller (wii/gcadapter.cpp). Its thread sleeps in IOS
until a USB controller comes or goes: a console without an adapter spends nothing on it. Both USB controller
interfaces are supported: version 5 (IOS 58) and version 4 (older IOS, some cIOS).

Project+'s loader opens /dev/usb/hid, never uses it and leaves it open when it starts a disc. The launcher changes
that name in the loader it has loaded, in memory only, so the game finds the interface free. The file on the card
stays as it is. The adapter in the game therefore needs launcher v53 as well as Game 13.

Game 13 follows PC 0.2.65 (7d1caa71). Not on a console: the PC launcher's skins (they need its files and
Dolphin's memory) and the random character filter (15 KB; RANDOM draws from everyone, as on a PC without a filter).
The plugin asks for 591,972 bytes of the Network heap; the adapter's 8 KB are in the Sound heap.

Tested in Dolphin against the official PC 0.2.65 client on a private server: Direct and Unranked, eight games, and a
best-of-3 room set, every confirmed frame compared, 0 different. With an emulated adapter as the only controller: the
launcher's menus, starting Brawl, its menus and a two-player match with rumble, on both USB interfaces.
Not tested with a real adapter or on a real Wii U.

## Game 14 and launcher v54: PC 0.2.74

Game 14 follows PC 0.2.74 (7ba262c1) and has the random character filter: hold the coin over a character and tap L.
A console plays Project+ alone, so the parts for REX, Raturdays and Brawl Minus are off, which pays for it: the plugin
asks for 587,060 bytes. Not on a console: the skins of other players and the launcher's added vBrawl songs.

Launcher v54: on the sign-in keyboard, A on a GameCube controller always types. With a Wii Remote pointing at the
screen it was taken as a click at the pointer.

Following the next PC version: tools/follow-pc. State and what is left: HANDOFF-GAME14.md.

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
