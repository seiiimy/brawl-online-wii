# Following a new PC version

The matchmaking server only accepts the newest version of Brawl Online. When the PC game updates, the Wii game cannot
play online until it follows. This folder is everything needed to do that, on Linux or in WSL on Windows.

A small PC change goes out by itself (a private job checks every 30 minutes). When both sides changed the same lines it
stops, and a person has to do these steps. It takes about 10 minutes without a conflict.

## Steps

You need `python3`, `git`, `make`, about 3 GB of disk, and a git sign-in that may push to this repository.

```
cd tools/follow-pc
python3 follow.py check          # {"pc": "0.2.75", "wii": "0.2.74", "newer": true}
python3 follow.py rebuild        # once on a new computer: must say SAME (your build equals the live game)
python3 follow.py build          # gets the PC release, puts the Wii port on it, builds the plugin
```

**If `build` stops with conflicts** (exit 3), it lists the files. They are in `work/up`. In each one:

- The lines after `<<<<<<<` are the new PC version, the lines after `=======` are the Wii port. Usually both are needed.
- Keep the Wii's `#ifdef WII_NATIVE`, `#ifndef WII_NATIVE` and `#ifdef WII_PLAYER` lines around the same code as before.
- Remove all three kinds of marks, then run `python3 follow.py resume`. If it does not build, fix the file it names and
  run `resume` again.

**Test it** (next section), then:

```
python3 follow.py publish --tested   # commits and pushes; GitHub signs it and puts it live
python3 follow.py verify             # "live: game 15 ..."
```

`publish` raises nothing by hand: the game number goes up by itself, and every Wii updates the next time its launcher
opens with internet. If the push to `crossplay/input-session` fails its checks, the last good game stays live.
Afterwards merge `crossplay/input-session` into `main`.

## What to test before `--tested`

Only in private: Direct with a friend's code or a private room. Never search Unranked with a build that is not published.
Put `work/result/PPOnline.rel` on a test card as `Project+/pf/plugins/PPOnline.rel`. The launcher refuses to start a game
file that is not signed, so start Project+ from its own app for this test.

1. The Wii signs in and the ONLINE page opens.
2. Direct against the new PC version: game and rematch, back to character select on both sides, same winner.
3. A private room with a best of 3 made on the Wii, and one made on the PC. Chat both ways.
4. If rooms or teams changed on the PC: 3 players, and 2V2.
5. Any "desync" line on the PC means stop. Do not publish.

If `follow.py build` prints an empty `"risk"` list, the release changed nothing a Wii contains or talks to, and it can go
out with a short Direct test.

## Things that go wrong

| What you see | What it is |
|---|---|
| `undeclared identifier`, or `no member named 'skins'` | New PC code uses something a Wii does not have. See "PC only" below |
| `the plugin asks for ... too many` | See Memory |
| `undefined symbol X` | New code calls a game function by name. Add it to `game-code/PPOnline/include/wii/dol.inc` or `EXTRA.lst` |
| The PC says the Wii is out of date | The version in `player.cpp`. `follow.py` sets it, so the PC game moved on again: start over |
| The PC says "match setup differs" | `NETCODE_VERSION` in `core/include/BrawlOnline/Engine.h` changed. The Wii's own session code (`source/wii`) must follow before anything is published |

**PC only.** Skins need the PC launcher's files, and the launcher's added songs are for vBrawl. The Wii has small stand-ins:
`include/skins.h` and `include/own_songs.h` (the `WII_PLAYER` part), and `PC_ONLY` in `PPOnline/Makefile` leaves their
`.cpp` out. When the PC adds a new `Skins::` function, add a stand-in that answers "no skin".

**Memory.** The plugin may ask for 592,000 bytes. Game 14 asks for 587,060. A Wii only plays Project+, so the parts for
REX, Raturdays and Brawl Minus are off (`-DPPON_...=0` in `PPOnline/Makefile`, `include/variant.h`). New PC code for other
mods can go the same way. Do not raise the limit: big costumes and 4 player games then crash while loading.

**What to read in the PC's changes.** Changes in `core/src/Rollback/GameplaySession.cpp` that write to the game's memory,
and new fields in the session's messages, are what can cause a desync. Everything under `launcher`, `website` and
`server/crates/accounts` can be ignored.
