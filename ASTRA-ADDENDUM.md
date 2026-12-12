# Brawl Online Wii preview 11

Brawl Online by sarahkittyy

Wii port by Hero88go and Seimy

**Windows** Download BrawlWiiSetupCheck.exe. It includes setup, updates and recovery.
**Mac or manual** Download BrawlWii-Mac-Manual.zip. Read START HERE - Claude.md in the ZIP.
**Recovery only** BrawlWiiRecover.exe offers just the PC recovery window.

If an SD gave WinError 123 or strange filenames, stop using that card.
Leave it and USB unplugged. Click Recover files on the original Windows PC.
Choose a backup from before the problem. The copy opens in a new folder.
Keep the originals. Do not format or write to the suspect card.

Use an empty spare FAT32 SD. Keep Brawl on USB. Choose Brawl is on USB,
select the SD, then Back up, install and pair. Lite downloads automatically
when needed. Backups are private. Do not send them or pairing files.

**Once set up** start Brawl Online Wii Check in Homebrew Channel with
internet and a correct Wii clock before launching Project+. The package
includes Wii Check 5. It upgrades itself to 6. Reopen Wii Check once after
a self-update, wait for the game module result, exit and start Project+
Launcher. No PC needed for subsequent signed Wii updates. Project+ alone
does not check for updates. Builds 2 to 4 need one paired PC launch to
migrate. An unpaired older card requires setup first.

On Wii press B for report options. A switches automatic numeric reports
on or off. 1 on Wii Remote or X on GameCube flags a problem once. Reports
are optional. Send Walter the receipt and a photo. These reports contain
versions, check counts and reason, with a 30 day lifetime. No gameplay
crash stack or account data is collected by this route.

This is a boot and update preview. Public crossplay, Wii chat and automatic
game crash capture are unfinished. Real USB hardware and macOS are untested.
Game 2 is unchanged. Windows helper fixes still require a new Windows EXE.

## SHA-256

- BrawlWiiSetupCheck.exe 8341b400136cd382181ff111a8d8f4ec0b937629ab78f5e43a5869aaabde1b31
- BrawlWiiRecover.exe ebed6c58b6cdbd1fb4f0d888c5f131dde2483d1a2c85bd7c395b7a9dd3b1ceaf
- BrawlWii-Mac-Manual.zip 6a23cd051eb319656a7ea7cb6cc55b349ce1d2d988e4d18a47647c694f939158
- game.bwg 3606c1357e3f9909cc94b13347b0cb35f1613b786e0dedb5de51b912a7249151
- checker.bwc aa9ee897b8d5897be1483aab842ecea55c20eeba7efca331e70cee5e92adb958
- NOTICES.txt e0993d138bffa14b80ba7237639debf3287ed6b21160a45159872f6caf298b40

## Astra and Claude update to the December 12 handoff

[Current release](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g2-c6) on crossplay/input-session. This supersedes the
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
migration to 6. Current source builds 6. Do not reuse counters. If rebuilding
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

### Evidence and remaining work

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
