# Project+ launcher graphics candidate

This optional source overlay for the guarded launcher is separate from the Wii Check update channel. It has no effect on the installed launcher, its pinned hashes or Game 3. Do not distribute it as a replacement for the current repair package.

## Design and behavior

Play and Settings use the Wii Check 10 layout with a green sidebar, framed blue panels, a turquoise selection and the original credits. The launcher uses FreeTypeGX fonts and native controls. It contains no PC textures, game data, online lobby or account implementation.

- Up and Down select Play, Wii Check, Add-ons, Settings and Exit. A confirms. B highlights Exit. Plus or GameCube Y opens About.
- Play displays the configured load method. This says nothing about media readiness. The original launch path and its USB behavior are unchanged.
- Wii Check exits the guarded launcher. Open Wii Check from Homebrew to update.
- Settings shows up to five options per page. A cycles a value. B closes an Auto Boot notice without saving. From the settings list, B saves changed values and returns. Leaving unchanged settings performs no write.
- Default Settings opens a separate confirmation. B cancels, A applies the defaults. A simultaneous B takes precedence. The About and bad boot popups remain available.
- If saving fails, A retries. B leaves the screen without another write. Check the card on a computer if failures persist.

## Storage behavior and limits

The overlay handles only the settings pages. It leaves the game boot path alone. When saving, it uses the original value mappings, updates changed loader keys and writes XML preferences under the active platform. This keeps a Wii override from masking a change made to a global preference. The XML serializer can reformat whitespace.

The writer checks the existing files, rejects unsupported input or files over 64 KiB, and prepares sibling files with a `.bo-new` suffix. It compares the staged bytes and checks for intervening changes before switching names. A `.bo-old` backup remains until both requested files have been replaced and checked. A failed replacement attempts rollback. A power cut between renames can leave files under either suffix. This is not atomic across the two files. Existing staged files or backups block a new save for that file. Preserve those files for inspection and compare against an independent backup before recovery. Do not test on the only working card.

## Review on a disposable build tree

1. Start with [BrawlModLauncher a31931d](https://github.com/iGlitch/BrawlModLauncher/tree/a31931d19cb8becef0213c7296b027425e067d16) using LF sources. Apply the existing console/launcher.patch from this repository with git apply --unidiff-zero --ignore-space-change as specified by the existing launcher build. Use the full guarded tree.
2. For the original logo, run `console/ui_assets.ps1` on Windows first. The generator packs its 96x96 RGBA pixels into GX texture tiles. Without `console/build/ui_data.h` the sidebar uses text alone. Run the following from this repo. Replace the graphics path with the guarded directory. The output directory must be new. The script checks both graphics sources and the settings header before generating any files. It does not verify other translation units.

```text
python launcher-ui/prepare.py path/to/Launcher/source/Graphics overlay
python launcher-ui/test_shell.py overlay
python launcher-ui/test_settings.py overlay path/to/Launcher/source/Patching
```

3. After reviewing the generated sources, copy only those five files into Launcher/source/Graphics in the disposable guarded build tree. Compile that launcher with its normal Wii toolchain. Do not overwrite a working SD or upload the executable through Publish Wii.
4. Check 4:3 and widescreen on hardware, TV margins, font spacing, long descriptions, all settings pages and popups. Test Homebrew exit, save and reload on disposable media. Compare USB and Auto under the conditions in [USB-PLAY-CHECK.md](../USB-PLAY-CHECK.md). Any production rollout requires separate review of the launcher distribution and recovery path.

The display test compiles the actual generated drawing and input methods with simulated fonts, GX, settings and scene transitions. It writes a drawing trace for two 640x480 examples. Use `--seconds 2400` before `--compiler` for 40 minutes of paced controller events. The separate storage test compiles the generated settings methods against the pinned TinyXML2, uses a temporary directory and interrupts each of the four renames. These tests cannot verify Wii linking, rendering on a TV, physical SD behavior, real boot or the reported black screen.

## Testing Play separately

Use the guarded copy of Launcher/source/main.cpp prepared above. The optional Play generator verifies this input and writes a separate source file. It does not change the distributed launcher, installed files, pins or Game 3.

```text
python launcher-ui/test_play.py path/to/Launcher/source/main.cpp path/to/Launcher/source/Graphics
python launcher-ui/test_play.py path/to/Launcher/source/main.cpp overlay
python launcher-ui/prepare_play.py path/to/Launcher/source/main.cpp play-candidate.cpp
```

The test extracts the actual Play button handler, argument construction, USB name filter, region choice, menu shutdown and BootHomebrew. It replaces Wii memory addresses, hardware calls, and the final jump with host buffers and assertions. It uses synthetic files, with the load method supplied to each case. The auto boot cases simulate the pre-handoff shutdown separately. They do not exercise the boot delay. A passing baseline means the recorded behavior was reproduced, including the negative IOS reload result being ignored.

The candidate leaves WPAD shutdown to BootHomebrew for Play, checks the loader length before reading its header, avoids a second texture release on read failure and requests return to the system menu if IOS reload fails. Loader selection stays unchanged. With several regional GCT files present, USB selection can request a non-US ID before RSBE01. Compare this against the known game region without deleting files.

For a hardware comparison use the generated file as main.cpp only in a disposable build tree. Keep the same menu, loader, settings, USB port and drive across runs. Test both the guarded baseline and candidate. Check an actual Wii for controller shutdown, IOS reload and loader handoff. A simulated jump does not verify USB mounting, Game 3 or gameplay.
