# December 12 crossplay verification

Seimy, keep preview 11. No SD changes or new installer are needed for this update.
The [recovery and update guide](ASTRA-ADDENDUM.md) still applies. Use an empty
spare card for testing and keep the damaged card unplugged. The current
release is for setup and update checks. It cannot join public games.

The exact Mac ZIP sent to MountainDewBatman [passed on macOS 15](https://github.com/seiiimy/brawl-online-wii/actions/runs/49041827824).
The job downloaded the private release, checked its digest, ran the executable
inside a path with spaces, downloaded and verified Wii Lite, staged the files
and verified the checker on disk. Finder interaction, Gatekeeper after a browser
download, physical SD writes and Wii boot remain unverified.

## Astra engineering update

Use crossplay/input-session. Read [DISC-TESTS.md](DISC-TESTS.md) for reproduction.
This pass rebuilt the desktop test REL and both native test configurations on
Sarah's f42d8f011f1386f59bf9f30b1411f1fc23cbec67. The test desktop includes
desktop-wifi.patch. All opponents and accounts were isolated. No Ranked or
public queues were used. The games preceded the optional chat key changes.
Both staging and non-staging overlays compiled again after those changes.

Direct with Friends and Unranked each completed a game and a rematch with
Classic input, delay -2, jitter and sync loss. The four games matched all
13,798 fighter checks and 6,907 controller comparisons, including 6,306
early samples consumed. Midpoint suggestions helped 329 times and hurt
zero times on those four traces. Companion login, history, winner, badge,
duplicate suppression and PC session retention passed against local services.
The strict matrix failed on the same 120 startup warnings as the stock
launcher. The separate disc check confirms baseline equivalence. Neither
measurement certifies production or hardware behavior.

Two additional mixed games tested live corrections. Direct predicted 87
frames and replayed 9. Unranked predicted 161 and replayed 13. The 6,222
fighter comparisons matched with no missing samples or RNG differences.
The [six-game report](f42-controlled-results.json) includes REL digests,
timings and test settings. Direct reached a 72 ms wait after startup in
the correction trial. This is not a latency guarantee. The separate
disc check now requires real early samples for Classic, complete trace
comparisons and at least one replay for prediction tests. All 33 targeted
Python tests passed, including invalid evidence and fault record cases.

The previous predict-09 trace still fails at frame 1097 on port 1. The new
firstDifferenceFields output isolates damageBits (desktop 0, Wii 0x3f800000).
Do not ignore it. Check offscreen damage cadence, camera and task ordering
against confirmed replay. Keep speculation experimental. The current test
only predicts one frame within 64-frame windows, with stock and time guards.
The one-million-confirmation GekkoNet comparison and 700,000 fixture frames
exercise prediction and ring behavior independently of the actual game.

## What still blocks a gameplay release

* Only staging.cpp calls menu.attach. The non-staging mailbox cannot
  create a session. It needs device authorization, persistent authenticated
  presence, actual Wii build and rule negotiation, and the game loop outside
  the scripted staging driver. Preserve distinct build keys and isolate
  test credentials. Verify against an unmodified, controlled desktop peer.
* mm.cpp can include a provisioned public chatKey on hello only.
  quick_chat.h implements GameCube selection and cancellation with a
  three-second timeout. The selector is not wired into the UI. Connect it
  only when chat is visible on character select and the rules menu is closed.
  Key provisioning, group authentication, encryption, replay protection,
  receiving, rendering, block and report behavior are still needed. See
  [ASTRA-HANDOFF.md](ASTRA-HANDOFF.md) for protocol sources and tests.
* stock_pair.py now saves a local 0/guest-fault.json when Dolphin logs
  a guest exception or invalid access, even on a nonzero runner exit with
  a readable log. The numeric record has bounded registers and recent
  frame numbers. Keep it private. It cannot capture hard hangs or a physical
  console exception. The deployed opt-in receipt service still handles
  checker reports only. See ASTRA-ADDENDUM.md for receipt lookup.
* No new signed module was deployed. Do not put staging plugins, test
  identities or test dumps on tester SD cards.
