# Physical Wii · USB black screen after Play

[Check 16 release and Hero handoff](HERO-HANDOFF.md) · [Experimental PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6)

Check 16 updated the checker UI and Homebrew listing. The Play candidate and USB trace experiment remain separate.

**Reported symptom** — Project+ opens, then the screen goes black after Play with Brawl on USB. Wii Check reportedly looked correct. The installed checker number, launcher repair state and exact USB layout are unknown. The incident has not been reproduced on physical hardware.

## What the versions tell us

- [Preview 16 notes](https://github.com/seiiimy/brawl-online-wii/blob/1936a08e907659606c72e7547ef51b1e57f151a3/ASTRA-ADDENDUM.md) document the desktop preparation update. Game 3 stayed unchanged. The companion-16 tag did not change the console sources relative to wii-321-g3-c10.
- Wii Check 10 offers an optional launcher replacement via + or Z, then A. The guard changes Update to exit to Homebrew and changes network startup and shutdown. Do not assume this fixes Play. Do not install it solely to troubleshoot this symptom.
- Existing reports contain checker and game markers, synthetic timing counts and reason. They cannot show where Play stopped. A successful timing test or local plugin receipt does not establish game boot. No console trace was available for this incident.

## First controlled test

1. Keep the healthy SD and original USB drive unchanged. Leave the same controller and USB port connected. Record the final Wii Check screen and whether it says the Update fix is available or already protected. Never use the card with the earlier WinError 123 incident.
2. Use the normal Project+ Launcher. Skip its Update option. Record Settings > Load Method if present. If it was Auto, compare one run using USB. Keep all other settings the same. Record the first screen after Play and the time. Restore the original setting after the comparison if appropriate.
3. If USB works and Auto fails, investigate selection before changing files. If both fail, the name test alone cannot explain the result. On separate disposable copies compare the original and guarded launcher while keeping loader.dol, Game 3, game drive and configuration constant. Verify the launcher's expected hashes and loader before drawing conclusions. Do not overwrite custom files or remove receipts.
4. If necessary, on a developer setup capture local progress immediately before and after USB mount, game ID selection, loader.dol read, IOS reload and loader handoff. Do not log account data, keys, paths or chat. Keep Wii and Windows evidence separate.

The [pinned launcher source](https://github.com/iGlitch/BrawlModLauncher/blob/a31931d19cb8becef0213c7296b027425e067d16/Launcher/source/main.cpp) checks names immediately under usb:/wbfs/ in Auto mode. Wii Check also inspects headers in the root, games and nested folders. A valid header under wbfs/title can therefore pass Wii Check yet fail Auto selection. A name match also cannot establish that the image is complete or readable. The new hint is advisory. It does not edit settings or launch a game.

## Candidate behavior

Wii Check still checks for updates on launch. On the results screen use **Minus on Wii Remote or L on GameCube** when Check now appears to repeat the signed online check. If the checker updates itself, exit and reopen it once to finish checking the game. A manual retry skips launch reports, local timing-file writes and the paired-PC fallback. Reopen the app to use the normal PC fallback. A local plugin verification no longer replaces the online check status.

From the repository root run the following with a C++17 host compiler. The screen harness uses simulated transport and buttons. The media fixture tests the difference between a recognizable header and Auto's name filter.

```text
g++ -std=c++17 console/test_media.cpp -o media-test
python console/run_media.py ./media-test
python console/run_update_screen.py
```

For publication use the hosted process in [AGENTS.md](AGENTS.md). Check TV layout, offline behavior, both controllers, consent, recovery and relaunch on hardware. Record actual USB and disc behavior separately from simulated results.
