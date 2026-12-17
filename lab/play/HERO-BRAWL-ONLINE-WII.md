# Brawl Online Wii · One app, one Play

**From Seimy to Hero88go and your agent · 16 December 2026**

Hero, please rename **Brawl Online Wii Check** to **Brawl Online Wii** and make it the only app players need to open. Bring the Project+ launcher's functions into Brawl Online Wii. Once setup is complete, pressing **A on Play once** should take the player to the Project+ title screen. No second launcher, second Play, or trip back to Homebrew Channel.

Keep the look players already recognize. Someone who just wants to play should be able to start without understanding IOS, file paths or which device holds each component. Someone with a custom setup should still have access to their settings.

## Where we are

The last verified public baseline was Check 22 / Game 4. Phase 2 is a local experiment. The offline **Play LAB** DOL opened the original Project+ launcher menu in Dolphin 2609b with a virtual SD. We also verified SD and USB arguments using the launcher's PowerPC parser. We have yet to demonstrate a complete USB boot, reach the game through this new path, or test it on a physical Wii.

**The next milestone replaces the launcher itself.** Phase 2 still executes `apps/project+/boot.elf`. Silently setting `autoBoot=true` would leave that dependency in place. Use the old launcher as a reference during development. The finished flow must work when its menu executable is absent.

## The player experience

| Screen or action | Expected behavior |
|---|---|
| Homebrew Channel and future Wii Channel | Show **Brawl Online Wii** with the familiar orb. Use the same name in the app, installer, update messages and guides. Keep Project+ branding and contributor credits visible. |
| Home | Focus **Play** by default. Show the detected game source and a short readiness message. Preserve the teal background, blue panels, mint selection, original fonts and TV-safe margins. |
| Play | Start with one press. Ignore held A until release during transitions. If a choice is needed, ask only about that choice. Remember an explicitly selected source while it remains valid. |
| Updates | Keep signed Brawl Online updates. Show which component is changing and whether a restart is needed. Preserve the installed online module, receipts and custom files. Do not invoke the stock Project+ updater over a modified install. |
| Add-ons and Settings | Offer these inside the app. Import existing preferences. Show common choices first and keep advanced loader options available. |
| Help and Exit | Put drive details, checks, repairs, credits and optional reports here or under Settings. Explain errors in plain language with Retry and Back. Keep Exit easy to find. |

Use the same flow with Wii Remote and GameCube controller. B goes back. HOME or START exits when safe. A slow network or failed news request should never block a valid local game. Keep online and local mode selection inside Project+ unless there is a specific reason to split them.

## Engineering plan

1. **Inventory the original launcher before replacing it.** Trace the exact Wii Lite 3.2.1 and Hero USB variants from startup through Play. Map every menu action, setting, default, config file, add-on operation, update operation, news panel and exit behavior. Record its equivalent in Brawl Online Wii and how to test it. Include source selection, language, video, aspect ratio, controllers, IOS and launch arguments. Flag any unsupported feature for review before removing the old entry.
2. **Move launch preparation into Brawl Online Wii.** Read the existing configuration and resolve the physical locations of the app, Project+ files and Brawl copy separately. Reproduce the verified arguments and device setup that the launcher passes to the game loader. Handle disc, USB WBFS, split WBFS and supported SD layouts. Preserve the physical USB identity even when mounted as `sd:` by Check.
3. **Keep the game loader separate from the menu.** A verified internal `loader.dol` may remain if needed. It should have no second user-facing launcher. Before transferring control, validate the appropriate loader and game files, then coordinate storage, controllers, network, IOS and memory handoff. Confirm access to the same USB after reload. Do not assume the Phase 2 ELF transfer can load a DOL unchanged.
4. **Remove hidden dependencies.** Audit `console/game.h`, `play_check.h`, `guard.h`, `sd_launch.h`, `project_launch.h`, `homebrew.h`, package scripts and channel forwarders. Current checks still expect original launcher files. Replace those checks with verification of the components actually used. Keep signature validation and recovery. Review source licenses and retain attribution before reusing code or assets.
5. **Make the rename safe for current users.** Change the display name first. Keep the existing app directory and update identity during migration. Accept both legacy and new names when refreshing metadata. Check that an upgrade from Check 22 leaves one working Brawl Online Wii entry and preserves settings, saves and Game 4. Never silently delete an existing Project+ installation. For fresh installs, package only one visible entry.

## What counts as done

- On a disposable clean install, remove the original Project+ menu executables from the test path. With only Brawl Online Wii visible, press A once and reach the **Project+ title screen**. Capture the transition and record which executable ran. Repeat after a cold restart.
- Repeat in modified Dolphin and on a real Wii with USB only, USB plus an empty SD, SD plus USB game, and disc where available. Test duplicate installations, a held button, no internet, missing files and a failed update. Verify that settings survive restart and recovery leaves user files intact.
- Recheck Seimy's physical crash at `SRR0 0x800264EC`, `DAR 0x20`. Confirm the game reads the patched `common2.pac` after IOS reload. A successful menu transition or a preflight file read alone cannot establish this.
- With isolated accounts, complete a Direct match and rematch against the normal PC client. Verify local play separately. Record **observed**, **failed** and **untested** results for each platform.

## Starting material and release boundary

The attached Phase 2 bundle includes the technical handoff, screenshots and two alternative patches. On a clean lab branch based on [56c9af7](https://github.com/seiiimy/brawl-online-wii/commit/56c9af761345a0e2284070d729a9c23547a32d79), use `Play-Check22-to-Phase2.patch`. If Phase 1 is already applied, use `Play-Phase2-only.patch` instead. Apply exactly one. See `Hero-Phase2.md` for reproduction details. This document supersedes its earlier product direction.

**Keep the work on an isolated branch. Seimy has not authorized publication.** A console-source push to `crossplay/input-session` triggers automatic publication. Return the feature inventory, a reviewable patch and test results to Seimy before any release.
