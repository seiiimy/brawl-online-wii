# Brawl Online for Wii: state on 2026-12-25, Game 14 and launcher v54

For Seimy. What works, what is left, and where to look. How to follow the next PC version: [tools/follow-pc](tools/follow-pc/README.md).

## Works

Tested in Dolphin against the official PC client on a private server, comparing every confirmed frame on both sides.

| Mode | Last tested |
|---|---|
| Direct, Unranked | Game 14, PC 0.2.74: 8 full games, 0 different |
| Rooms, best-of sets, history | Game 14, PC 0.2.74: best of 3, 0 different |
| Rooms with 3 players | Game 14, PC 0.2.74: 2 games, 0 different |
| Rooms with 4 players, everyone for themselves, and custom teams | Game 12, PC 0.2.64. Not run again since (2V2 below has 4 players) |
| 2V2, with a partner's party code | Game 14, PC 0.2.74: 4 players, 2 games, 0 different |
| Chat and quick chat, sitting out, leaving and joining again | Game 14, PC 0.2.74: works both ways, 0 different |
| Sign in on the Wii | v54: signed in to the real server. The password is never written to the card |
| GameCube controllers on the Wii U adapter | Game 13, with an emulated adapter only |

**Fixed in v54:** with a Wii Remote pointing at the TV, pressing A on a **GameCube controller** on the sign-in keyboard
typed nothing and jumped between email and password.

## Not done

**Needs a real console. Dolphin cannot show these:**

1. Speed with 3 and 4 players.
2. The red crash screen after an update (v48, v50). v51 to v54 have the fix, but no real Wii has confirmed it.
3. The Brawl Online channel on the Wii Menu. If it does not appear, send `apps/brawl-wii-check/channel.txt`.
4. The Wii U adapter with a real adapter.
5. Signing in on the Wii itself.

**Missing or different from the PC:**

6. **Ranked.** Refused with a line, on purpose (Hero's decision, 2026-12-20).
7. **Two room rules.** A room with the *ledge grab limit* or the *Ice Climbers clause* on is refused with "Update to play
   with these rules." Both are off by default and can only be set in the PC launcher. To add them:
   - Accept `ledgeGrabLimit` (0 to 255) and `icsFdClause` in `source/wii/rules.cpp` (`known`, `readRules`, `writeRules`).
   - Limit: port `CheckLedgeGrabs` and `ReadGameResult` from the PC's `GameplaySession.cpp` into `decideOutcome`
     (`set_steps.cpp`). The count is at ftOwner data +0x8F0. At a time-out that the limit decides, the PC also writes 1 to
     `RankedFirstAddr`, so no sudden death follows. The Wii must write it on the same frame or it desyncs.
   - Clause: port `CharacterClauses` and the `fd_side` part of `EvaluateSteps` from `SetFormat.cpp` into `evaluateSteps`.
8. **4 players:** the Wii goes 1 frame ahead, the PC 7. At a high ping it waits more often. There is no idle fighter heap
   for the saved images (`source/wii/rb_mem.cpp`, `setPlayers`).
9. **Skins** other players use are not shown, only the normal costume. **Other mods** (vBrawl, REX, Brawl Minus) and
   **replays** are PC only.
10. **Early inputs** look at a Wii U adapter once a frame, not every 2 ms as on the console's own ports
    (`source/wii/suggest.cpp`). It costs a little prediction, never correctness.

**Small things:**

11. When a Project+ file on the SD is missing or changed, Play says "USB Project+ loader.dol missing". The real reason is
    the line at the bottom of the screen (`findMedia` in `console/main.cpp` shows the second drive's problem).
12. The matchmaking server gets the play key without encryption, on the PC too. It needs a change on Sarah's server.
13. Open pull requests here: #11, #6 and #1. All are from before Game 8 and can probably be closed.

## If something breaks

- Last good game: set `gameplay/PPOnline.rel` and `gameplay/upstream.json` back to the older commit's files and push. It
  goes out under a new number.
- Crash photos: the numbers after SRR0, LR and DAR are what matter. Say which launcher and game version, and what was on
  screen just before.
