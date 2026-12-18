# Astra handoff · Brawl Online Wii · December 14, 2026 (evening)

For Seimy's new Astra account. Read this file, then `AGENTS.md`, before doing anything.

## 1. Connect the account to GitHub

The repository is **private** and owned by **seiiimy**: <https://github.com/seiiimy/brawl-online-wii>.

1. In Astra's settings, connect GitHub and sign in as **seiiimy** (the owner account). Allow access to `seiiimy/brawl-online-wii`.
2. If Astra signs in as a different GitHub user, add that user on GitHub: repo **Settings → Collaborators → Add people**, with **Write** access.
3. For publishing, the account must be able to push to `crossplay/input-session` and run Actions. Never paste tokens, passwords or signing keys into chat, files or commits.
4. Check: clone the repo and run `git log -1 origin/crossplay/input-session`. It should show `bd068a6` or later.

## 2. What is live right now

| Item | Version | Proof |
|---|---|---|
| Wii Check | **20** | Release `wii-321-g4-c20`, Publish Wii run 49423862297, live bytes confirmed |
| Gameplay module | **Game 4** (`gameplay/PPOnline.rel`, 518,044 bytes requested) | Same run, commit `bd068a6` |
| Windows installer | `windows-setup-abacd0f` | Spanish on Spanish Windows, USB/disc choice, game drive hidden from the SD list |
| Wii channel (forwarder) | `Brawl-Online-Wii-Channel.wad` (title `BOWP`) | Built and booted in Dolphin; not in the repo, not yet tried on a real Wii Menu |

Shared branch: **`crossplay/input-session`**. Hero's lab branch `lab/dec13-usb-mode-tests` is merged into it.

## 3. What changed today

- **Check 19:** the + / Z launcher swap is no longer offered. It was the likely cause of the USB black screen after Play. Players who installed it can use **Game info → A: Review original launcher restore**. Check 20 keeps this.
- **Game 4:** the Wii now plays full sets, with rematches, against the **unmodified** Brawl Online PC client.
  - After Game Set the PC host keeps last game's `init`, `setup` and `lock` in its messages for a while. The Wii used to drop every such message, stopped hearing the PC, and both timed out.
  - `source/wii/response.cpp` now discards only the stale parts. `source/wii/staging.cpp` advances the rematch on the connected-set grid (`SCREEN_ONLINE_BUSY`).
- **Installer:** first screen says "My Brawl is on a USB drive / is a disc", in Spanish on Spanish Windows. The drive holding Brawl is hidden from the SD list. Project+ always goes on the SD.

## 4. Verified in Dolphin (not real hardware)

Stock Dolphin 2609b for the Wii side. The **unmodified Brawl Online 0.2.48** PC client on the other. Isolated local service with disposable test accounts. Jitter and packet loss enabled.

- **Accounts:** signup, email verification, companion sign-in, friend request, Direct codes. Pass.
- **Direct set with rematch:**
  - game 1: 7,388 fighter checks with 0 differences, 3,696 controller frames with 0 mismatches;
  - game 2: the same.
  - History recorded, sessions agree.
- **Stage select:** each side shows the other's live cursor at the same position. The chosen stage loads on both.
- **Character select:** each side shows the other's portrait and pick. The stock PC never sends its CSS hand, not even PC to PC, so the moving hand is not shown cross-platform without a PC-side change.
- **Warnings that are not Wii faults:**
  - The PC's memory warnings are the same ones a stock PC logs against another stock PC.
  - One extra warning at stage select, `0x806bf3b8`, is a Project+ 3.2.1 scene query.
  - The 120 Wii boot warnings match a clean Project+ boot.

## 5. Open work (in priority order)

1. **USB-only Project+ (no SD card).** In progress on Hero's PC, **not ready**. Do not tell players it works yet.
   - Launcher and loader already run from USB in an emulated-USB Dolphin.
   - The in-game file driver is being changed to reuse a USB handle the loader opens before launch. On real Wiis, d2x cIOS 249 blocks opening `/dev/usb2` while a game runs.
   - It ships as a separate package with its own instructions.
2. **Real Wii test of Check 20 + Game 4.**
   - Boot to the title screen from USB.
   - A Direct match by friend code against a PC, then a rematch.
   - Unranked.
   - Report the Check/Game numbers shown, the last screen reached and anything frozen.
3. **Unranked in Dolphin.** The scripted Wii never picks a character on the Unranked grid, so no automated Unranked match has run yet. Fix the test (pad script / scripted START), not the game, unless a real failure shows up.
4. **USB black screen.** Confirm on hardware that the original launcher works from USB.
5. **Wii channel.** Test `BOWP` on a real Wii Menu before handing it out.

## 6. Reproduce the tests

Follow `SEIMY-LOCAL-TESTS.md`. Today's runs used:

- Native source: upstream `sarahkittyy/brawlonline.net` at `580a5e2` + `wii-native.patch` + `wii-history.patch` (server part). Both apply cleanly.
- PC side: the stock 0.2.48 client unpacked from Sarah's official installer into a separate test folder, with the account file (`User/Online`) left out. Point `APPDATA` at that folder for the test process only.
- One suite at a time. The local service uses fixed ports 55479, 18184, 43314–43315. Stop only the processes you started.
- Every test emulator runs hidden and muted. `tests/scene_hidden.ps1` now adds Dolphin's mute switch and accepts unquoted `-u` paths.
- Direct set with rematch (from `game-code/PPOnline`, env as in `Test-BrawlLocal.ps1` plus `BO_INVITE_TEST=1 BO_SSS_WANDER=1`):

```
py -3.12 -u tests/mixed_matrix.py OUTDIR --predict-test --full-set --rematch --check-companion --approach --jitter --wii-delay=-2 --private-bridge --wii-disc --desktop-host --friends --stages 1
```

- `BO_SSS_WANDER=1` keeps the PC cursor moving on stage select for a few seconds, so both cursors can be checked, and makes the PC host pick the rematch stage.
- Run **one stage per invocation**. Several stages in one run reuse accounts and fail on a harness check.

## 7. Rules

- Pushing a changed `gameplay/PPOnline.rel`, console sources, `sparse_undo.h` or the publish workflow to `crossplay/input-session` **publishes to every Wii**. Do integration on a separate branch. Only promote tested player builds.
- Never put test/staging RELs in `gameplay/`. Never force-push or reset the shared branch.
- Use only disposable test accounts on an isolated local service. No personal logins, no public queue automation, no Ranked.
- Keep the damaged original SD untouched.
- Keep Melee and Walter out of this repository.
- Credits stay: "Brawl Online by sarahkittyy" and "Wii port by Hero88go and Seimy".

## Paste into a fresh Astra window

> Take over Brawl Online Wii with Hero88go. Repo seiiimy/brawl-online-wii, branch crossplay/input-session. Read ASTRA-HANDOFF-2026-12-14.md and AGENTS.md completely first. Connect GitHub as described there. Check 20 and Game 4 are live. Work the open list in order, test in Dolphin with isolated accounts before any publish, and report what you verified versus what still needs a real Wii.
