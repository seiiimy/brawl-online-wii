# Brawl Online Wii · Play menu prototype

For Hero88go and Seimy. Source patch for review on a separate lab branch based on [Check 22](https://github.com/seiiimy/brawl-online-wii/commit/56c9af761345a0e2284070d729a9c23547a32d79). The local Git history is a selected-file snapshot. Apply the patch to a full clone. Keep it off the publishing branch.

## What to try

Play opens a read-only file check. B returns to the menu. On success a second A exits Wii Check through the normal Homebrew path. Open Project+ Launcher and choose Play manually. There is no direct executable handoff yet. Do not select Project+ Update.

The main rows are Play, Updates, Game info, Options and Exit. Options contains Reports, Menu files and the eligible test apps. Both test apps require a separate confirmation. B backs out of Options. Minus/L, 1/X, 2/Y and HOME/START keep their original functions. The automatic update flow still runs at startup.

The checker compares the existing boot.dol and RSBE01.GCT hashes as a pair. The USB pair avoids the stock SD loader repair flow. A separate read probe opens loader.dol, boot.elf and pf/system/common2.pac on the active Project+ volume and reads the first byte. This establishes neither full integrity nor visibility after IOS reload. Brawl media status is informational. No media selection or persistent settings changes are made by Play.

## Apply and verify on a clean lab branch

```sh
git apply --check Play-Phase1.patch
git apply Play-Phase1.patch
python3 console/run_update_screen.py
python3 console/run_play_menu.py
python3 console/run_recovery.py
python3 console/run_self_update.py
g++ -std=c++17 console/test_load_method.cpp -o /tmp/check-method && /tmp/check-method
```

These five host tests passed locally with Clang on Windows. The menu test uses fixture graphics and simulated hash results. The controller test uses simulated I/O. No Wii DOL, Dolphin run or hardware validation in this phase.

## Next milestone

Verify the expected paths, Homebrew metadata, arguments and IOS permissions against the original SD and USB packages. Preserve the physical device identity across unmount. Pin and validate the full executable and loader before any direct handoff. Compare the normal launcher and the integrated launch with identical media, both with a blank SD and without a card. Track the separate Play crash at SRR0 0x800264EC. Do not ship the laboratory emulator adapter.
