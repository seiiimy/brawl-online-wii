# Project+ launcher graphics candidate

This optional source overlay is separate from the Wii Check update channel. It has no effect on the installed launcher, its pinned hashes or Game 3. Do not distribute it as a replacement for the current repair package.

## Design and behavior

The [desktop layout](https://github.com/sarahkittyy/brawlonline.net/blob/f42d8f011f1386f59bf9f30b1411f1fc23cbec67/docs/design/launcher-redesign.md) and [sidebar](https://github.com/sarahkittyy/brawlonline.net/blob/f42d8f011f1386f59bf9f30b1411f1fc23cbec67/launcher/src/renderer/app/shell/sidebar.module.css) informed the dark navigation column and right-aligned action. The Wii version uses existing FreeTypeGX fonts, flat GX shapes and native controls. It contains no PC textures, game data, online lobby or account implementation.

- Up and Down select Play, Wii Check, Add-ons, Settings and Exit. A confirms. B highlights Exit. Plus or GameCube Y opens About.
- Play displays the configured load method. This says nothing about media readiness. The original launch path and its USB behavior are unchanged.
- Wii Check exits the guarded launcher. Open Wii Check from Homebrew to update.
- Settings reads the existing list in groups of five. A cycles the current value or invokes the existing reset action. B calls the existing save routine and returns. The page markers track the selection.
- The two original input handlers are preserved, as are the bad boot, About and Auto Boot popups. The static shell replaces the old news strip and menu entrance animation.

## Review on a disposable build tree

1. Start with [BrawlModLauncher a31931d](https://github.com/iGlitch/BrawlModLauncher/tree/a31931d19cb8becef0213c7296b027425e067d16) using LF sources. Apply the existing console/launcher.patch from this repository with git apply --unidiff-zero --ignore-space-change as specified by the existing launcher build. Use the full guarded tree.
2. Run the following from this repo. Replace the graphics path with the guarded directory. The output directory must be new. The script checks both graphics sources before generating any files. It does not verify other translation units.

```text
python launcher-ui/prepare.py path/to/Launcher/source/Graphics overlay
python launcher-ui/test_shell.py overlay
```

3. After reviewing the generated sources, copy only those three files into Launcher/source/Graphics in the disposable guarded build tree. Compile that launcher with its normal Wii toolchain. Do not overwrite a working SD or upload the executable through Publish Wii.
4. Check 4:3 and widescreen on hardware, TV margins, font spacing, long descriptions, all settings pages and popups. Test Homebrew exit, save and reload on disposable media. Compare USB and Auto under the conditions in [USB-PLAY-CHECK.md](../USB-PLAY-CHECK.md). Any production rollout requires separate review of the launcher distribution and recovery path.

The host test compiles the actual generated drawing and input methods with simulated fonts, GX, settings and scene transitions. It writes a drawing trace for two 640x480 examples. It cannot verify Wii linking, rendering on a TV, SD writes, real boot or the reported black screen.
