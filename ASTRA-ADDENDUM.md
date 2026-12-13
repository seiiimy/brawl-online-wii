> [Wii Check 16 and Hero handoff](HERO-HANDOFF.md) covers the Wii release. Companion 16 below is the desktop preview.

# Brawl Online Wii preview 16

Brawl Online by sarahkittyy

Wii port by Hero88go and Seimy

[Companion 16](https://github.com/seiiimy/brawl-online-wii/releases/tag/companion-16)
adds **Prepare Brawl** for Mac and Windows. See [Mac steps](CLAUDE-MAC.md).
NKit CLI 3.2.2 comes from [Nanook](https://github.com/Nanook/NKit/releases/tag/v3.2.2).
The helper verifies the platform ZIP before extraction. No game data is sent.
Run companion/sign_prep.ps1 with a fresh increasing -Version after testing
brawl_sd.py. Keep worker/prep-client.bin stable. Verify the BWP2 signature
and deploy the worker with the unchanged Wii packages. Test older and current
clients. Only the game-preparation module updates this way. Repackage the
desktop shell for changes to the bootstrap or Windows UI.

**Windows** Download BrawlWiiSetupCheck.exe. It includes setup, updates and recovery.
**Mac or manual** Download BrawlWii-Mac-Manual.zip. Read START HERE - Claude.md in the ZIP.
**Recovery only** BrawlWiiRecover.exe offers just the PC recovery window.

If an SD gave WinError 123 or strange filenames, stop using that card.
Leave it and USB unplugged. Click Recover files on the original Windows PC.
Choose a backup from before the problem. The copy opens in a new folder.
Keep the originals. Do not format or write to the suspect card.

For a healthy existing installation, leave SD and USB connected.
For a new USB setup, keep Brawl on USB. Choose Brawl is on USB,
select the SD, then Back up, install and pair. Lite downloads automatically
when needed. Backups are private. Do not send them or pairing files.

**Once set up** start Brawl Online Wii Check in Homebrew Channel with
internet and a correct Wii clock before launching Project+. The package
includes Wii Check 10. Reopen Wii Check once after
a self-update, wait for the game module result, exit and follow the media instructions below. No PC needed for subsequent signed Wii updates. Project+ alone
does not check for updates. Builds 2 to 4 need one paired PC launch to
migrate. An unpaired older card requires setup first.

On Wii press B for report options. A switches automatic numeric reports
on or off. 1 on Wii Remote or X on GameCube flags a problem once. Reports
are optional. Send Walter the receipt and a photo. These reports contain
versions, check counts and reason, with a 30 day lifetime. No gameplay
crash stack or account data is collected by this route.

This is a boot and update preview. Public crossplay, Wii chat and automatic
game crash capture are unfinished. Physical Wii boot remains unverified.
Game 3 is unchanged from preview 13. Windows helper fixes still require a new Windows EXE.

## Play black screen or Update exception

The menu with Play and Update belongs to Project+. Skip that Update.
If the Wii shows a DSI exception, press RESET once. For a persistent black
screen after Play, restart once. Keep the card inserted. Check the version
inside Brawl Online Wii Check. Homebrew can retain an older metadata label.
A photo of the DSI alone does not establish ISO damage or a specific build.

* SD game with a verified US header and recognized file sizes ? eject any
  disc. Press A only when offered Add Brawl SD Test. Wait for confirmation.
  Exit and open Brawl SD Test from Homebrew. The app uses a copy of the
  verified 3.2.1 loader with SD mode. See [SD layouts](CLAUDE-MAC.md).
* USB game ? leave the game on USB. Use the USB launcher after the
  checker verifies the plugin. Decline the Project+ updater.
* Missing checker ? with Homebrew Channel set to SD, a Mac with Wiiload
  can send the intact brawl-wii-check.zip over the local network. Use only
  for a new install. Cancel any overwrite. The full Mac ZIP is for staging
  on the Mac. Do not send it through Wiiload.
* If stuck, capture the final Wii Check screen, exact Homebrew app opened,
  last successful screen and receipt if reporting is enabled. Keep the card
  in place. Do not change game files based on this exception alone.



Open Brawl Online Wii Check from Homebrew with internet. Reopen it after
the automatic update. To repair the stock Project+ launcher, press + on
Wii Remote or Z on GameCube when offered, then A to confirm. Keep power on.
Wii Check backs up the original in apps/brawl-wii-check/stock321.dol.
Update in the repaired launcher exits to Homebrew. Run Wii Check for updates.
On SD use Brawl SD Test when offered. Keep USB games on USB.
Mac users can choose ISO, RVZ (requires Dolphin tooling), or a WBFS part.
See START HERE - Claude.md. Never overwrite a custom setup.

Dolphin verified installation and backup. Physical boot and crossplay
are unverified. Game 3 is unchanged. This is a menu test.

## Wii Check 10 preview 15 archive hashes

- BrawlWii-Mac-Manual.zip c35287db0f7687d6c4c5a0b51e089661973e9fd5a61059c828a3f1629d05e48d
- checker.bwc 51446029812a9e74facd479452b42904a1dbbb426be83f03a87874c11d546526
- game.bwg 9ede3d188b42a9221396cc11db6eae9d54932e808fcf38c5d26cb1be24a021bf
- NOTICES.txt e0993d138bffa14b80ba7237639debf3287ed6b21160a45159872f6caf298b40
- BrawlWiiRecover.exe ebed6c58b6cdbd1fb4f0d888c5f131dde2483d1a2c85bd7c395b7a9dd3b1ceaf
- BrawlWiiSetupCheck.exe 0cc998b96fe76e53490be3b57eb7a1a7ba4aef2bd08dc2cff362519270703d2e
- brawl-wii-check.zip 0d82530126337dfebff9922ac932eadab333e3e4393b536034c590e48116945e

## Astra and Claude update to the December 12 handoff

[Current release](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c10) on crossplay/input-session. This supersedes the
PC-only update instructions in the older handoff. Keep the earlier gameplay
results and limitations. [Original engineering history](ASTRA-HANDOFF.md)
and [Mac steps](CLAUDE-MAC.md) remain available.

### Seimy's incident

A screenshot showed Windows error 123 and an invalid-looking directory
entry under D:\apps\brawl-wii-check. No cause has been established. The
old app stops on errors. Preview 11 preflights that directory, including
before writing a checker. A complete backup uses a .bws manifest and its
files directory. An interrupted .partial list may reference only some files.
Recover files verifies the original manifest hash for completed snapshots
and each referenced object. It skips unsafe names and missing or damaged
objects and keeps a local Recovery-report.txt. It cannot recover unlisted
data. It does not repair the SD or certify the filesystem.

Look in %LOCALAPPDATA%/BrawlWii/Backups on the paired PC and recover into
%LOCALAPPDATA%/BrawlWii/Recovered. Ask only for counts, first error,
screenshot and UTC time. Do not request recovered contents. Check the
previous backup date before any reset. Never reuse the suspect card for
a test. The USB game drive is separate from the SD. If new issues appear,
reproduce on a disposable folder or spare image, record a regression,
then retest. Keep both testers' reports separate.

### Report lookup

The direct client uses HTTPS plus a channel MAC and checks a pinned P-256
release signature before installing a newer package. The channel key is
present in the distributed client. Treat reports as untrusted hints. A
receipt proves a successful service response, not who sent it. The last
eight hex digits match the suffix of a report key. Only an authorized
Cloudflare maintainer can list or retrieve records. Use the private
worker/wrangler.toml on the maintainer PC, never a credential in chat.

    wrangler kv key list --binding REPORTS --remote --prefix report- -c worker/wrangler.toml
    wrangler kv key get FULL_REPORT_KEY --binding REPORTS --remote --text -c worker/wrangler.toml

version is the checker that made the request. build is the installed game
marker, zero if missing. count and failures refer to the timing test.
Reason 1 means opted-in launch, 2 a failed synthetic check, 3 a manually
flagged game problem. Automatic reporting is off until enabled. Offline
delivery is not guaranteed and there is no durable retry queue. A hard
freeze needs a photo, time and next-boot flag. There is no automatic
forwarding to Walter. Use the existing single Walter queue for follow-up.
The old PC file latest.json is only a LAN fallback. Its absence after a
successful direct check is expected. No tester recovery has been confirmed.

### Reproduction and deployment

The live URL and checks are in companion/channel.py. The worker never
receives the signing key, game credentials or GH credentials. Copy
worker/wrangler.example.toml into a private working configuration on an
authorized deployment PC. Preserve the existing namespace and channel
provisioning. Do not rotate keys or deploy a second instance casually.
The channel.bin file and console/build/channel.h are local-only matching
32-byte channel material. The CNG release key is separate. Never commit
them or publish service credentials. A private checkout alone cannot
deploy the production service.

Set BEARSSL_SRC to BearSSL with inc/bearssl.h and BEARSSL_WII to the
PowerPC libbearssl.a. Retain its license. roots.c holds Mozilla public
roots. Run console/ui_assets.ps1, console/build.sh and console/sign.ps1 on
the authorized toolchain. Keep the checker version, signature, compiled
pin, version labels and metadata aligned. The preview 11 EXE and manual
ZIP were deliberately retained at bootstrap 5 to validate autonomous
migration to 6. Current source builds 10. Do not reuse counters. If rebuilding
the Mac ZIP update the staged hashes in the .command and handoff as well.
Windows packaging includes logo.png, game.bwg, NOTICES.txt and signed
console assets. Exclude numpy, scipy, pandas, matplotlib and IPython.
Optional Pillow reads only cached game-assets/theme files for local UI
rendering. The Wii uses a bounded on-card font atlas on supported new
installations and a built-in fallback elsewhere. The package does not
include the user's game fonts. The style is adapted for TV output.

Run py -3.12 -m unittest discover -s companion. Run
py -3.12 companion/publish_wii.py PATH_TO_SARAH_CLONE for compatibility
and add --release VERIFIED_DIRECTORY for the tested release push. The
command checks upstream, verifies signatures and digests, pushes the
branch, updates the Wii service and verifies its bytes, then creates the
GitHub prerelease. Check both destinations on any failure. The release
folder includes game.bwg, checker.bwc, NOTICES.txt, notes.md with hashes,
dist/BrawlWiiSetupCheck.exe and optionally the Mac ZIP and recovery EXE.
Set BRAWL_WRANGLER_JS to the local wrangler.js if needed. Normal source
pushes never install executable files. Review Sarah's code changes first,
including protocol and game data changes, then build a Wii-specific release.
Dolphin and Emissary builds cannot run on a Wii.

### Preview 14 verification

Seimy?s media and recovery work is included. 65 companion tests passed.
Windows setup smoke and macOS 15 staging passed. Dolphin upgraded 8 to 9
over the live service, then verified the exact Game 3 bytes after reboot.
Host tests covered split lengths, a missing middle or final part and bad
alignment. This does not confirm a physical SD boot, Wiiload transfer,
or a fix for Project+ Play or its own update crash. The SD test bypasses
that menu. The signed channel still requires the original signing PC.

### Historical preview 11 evidence

38 companion tests passed. Recovery covered complete, interrupted, malformed
and unsafe lists with source media absent. The Windows EXE passed smoke.
The Mac helper passed Bash syntax and package checksum checks only. In
Dolphin a fresh Wii Lite FAT32 copy without a PC server downloaded the exact
game 2 REL. The direct client updated from an earlier test build to 5.
The deployed 5 then fetched 6 and restarted from the upgraded card, showing
game 2 current. One emulator attempt stopped on a temporary FST warning,
so verification used a clean profile. Two synthetic report keys were
found and a receipt matched the retrieved numeric record. No physical Wii
or macOS claims. Direct and Unranked production login, rollback parity,
encrypted player chat and actual crash persistence remain engineering work.
