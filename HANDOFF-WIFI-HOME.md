# Wi-Fi in the game and the way back to the Wii Menu (2026-12-27)

After Game 15 and launcher v55. The PC version is still 0.2.77. **Not confirmed on a real Wii yet.**

## Game 16 stopped at boot from USB, Game 17 moves the network start

On Seimy's Wii (Brawl on USB, cIOS 249) Game 16 stopped every time while starting, with `BO USB D` on red: the USB
driver waited 10 s for a disc command that never ended (`usb-only/usbdrv/usbdrv.c`, `request`). Game 15 did not. The
likely cause is the network start, which ran from the online threads while the main menu loaded. Game 17 makes it once,
in the plugin's `_prolog`, as Peak+ does, with nothing else loading: the boot stays black 4 to 14 s longer. The online
threads only ask for the address. The HOME ban now begins at the main menu, not at the first frame.
**The cause and the fix are not confirmed on the console yet.**

## What was wrong

- **No internet in the game.** The plugin opened `/dev/net/ip/top` and asked for an address without starting IOS's
  network. Dolphin answers anyway, a console does not. `include/wii/net_start.h` now starts WiiConnect24's socket
  (`/dev/net/kd/request`, 6) and the socket layer (`ip/top`, 31), then waits for an address. The order comes from Peak+ (RJW34/peak-plus, `online/ppw_net_wii.c`), measured there on a real Wii.
- **Frozen on the way to the Wii Menu.** `home_eng.pac` needs 0xD0260 + 0x1D000 bytes of the Network heap, which the
  plugin does not leave. The HOME Menu is now banned in every scene, not only in a match. **Hold HOME for one second**
  (Wii Remote or Classic Controller) to leave for the Wii Menu, except in a match.
- **Launcher.** Up to three attempts at the network and at DNS (`console/net_up.h`).

## Limits

- Peak+ saw the second start crash the game on IOS 58, and work on IOS 56. So the network is started on IOS 56 and on a
  cIOS (249, base 56) only. On another IOS the game does what Game 15 did.
- A cIOS with base 57 or 58 in slot 249 is not told apart, and could crash on going online. Use base 56.

## Evidence

- The compiler was rebuilt from its source. It gives Game 15 byte for byte, so it is the same toolchain.
- The plugin asks 591,708 of 592,000 bytes. `tests/test_wii_net_start.py`: on a simulated IOS.
- No Dolphin match was played on this build. Session, rollback and match code did not change.

## To check on a console

0. The game starts from USB.
1. ONLINE signs in over Wi-Fi, also as the first thing after a cold start.
2. HOME held on the main menu and on character select opens the Wii Menu.
3. HOME in a match does nothing. Direct and a rematch work as before.

To go back: restore `gameplay/PPOnline.rel` and `gameplay/upstream.json` from commit 8737d65 and push. It goes out under
a new number.
