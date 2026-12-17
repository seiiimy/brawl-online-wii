# Seimy → Hero88go · Brawl Online for Wii v25

16 December 2026 · Branch `lab/seimy-handoff-v25` · Review only

Hero, your [v25 implementation](https://github.com/seiiimy/brawl-online-wii/commit/c5db643a6074c4fde04a5ea18b58c6e6771cb9bb) supersedes our Phase 2 experiment. Continue from your current source. This branch preserves v25 unchanged and adds reference material only. Read [AGENTS.md](AGENTS.md) first. Please keep work on a lab branch. A push to crossplay/input-session publishes to players. Do not merge this archive into the release branch.

## What Seimy wants

One recognizable Homebrew entry, one A press on Start, then the Project+ title screen. Keep the existing Brawl Online art, typography, colors and controller hints. Preserve advanced settings without making casual players understand paths or IOS. Seimy proposed “Brawl Online Wii”. The current label is “Brawl Online for Wii”. Keep existing install paths compatible.

## Where to resume

1. Review [Start](console/start.h), [the UI loop](console/main.cpp) and [3.2.1 validation](console/game.h). v23 bypasses the launcher menu. v24 checks the GCT and common2.pac before boot. v25 accepts apps/brawl-wii-check/loader.dol with Project+ on the same drive, keeping a fallback to the existing launcher folder. Verify both clean installation and upgrade from Check 22, including where the correct loader comes from. Keep the legacy installation until both paths pass.
2. Compare the original launcher's settings, add-ons, game source, recovery and return behavior with v25. Record what already works before porting missing user controls. Verify tap vs held A and readable errors for missing files. Keep one primary Start action.
3. Recheck USB on the modified Dolphin build with isolated profiles and accounts, then on a real Wii. Test WBFS plus Project+ on the same USB with SD absent and with an empty SD inserted. Compare against SD plus disc. Record loader hash, resolved codespath, game source, IOS transitions, actual common2.pac read after reload, plugin initialization, title, Direct and rematch. Check updates and restart separately. Preserve the user's media.

Seimy saw SRR0 0x800264ec, DAR 0x20 shortly after Play with an empty SD inserted and Project+ on USB. Wii Check also reported no folder on SD. Hero's v24 notes connect this fault to a failed common2.pac read. A preflight file check cannot prove access after reload. Hero reports v25 reached the plugin in Dolphin with SD, disc and no apps/project+ folder. The same-drive USB cases remain unconfirmed here.

## Historical evidence only

The following files predate v25. Their version, branch and patch instructions apply only to reproducing the old experiment on 56c9af7. Never apply these patches to v25 or install the lab DOL as an update. Our isolated Phase 2 run reached the stock launcher menu only.

- [Original requirements](lab/play/HERO-BRAWL-ONLINE-WII.md) and [interface mockup](lab/play/Plan-Brawl-Online.html)
- [Phase 1 notes](lab/play/Play-Phase1.md) and [patch](lab/play/Play-Phase1.patch)
- [Phase 2 reproduction and hashes](lab/play/Hero-Phase2.md), [complete Check 22 diff](lab/play/Play-Check22-to-Phase2.patch) and [incremental diff](lab/play/Play-Phase2-only.patch)
- [Offline test build](lab/play/Brawl-Play-LAB-Phase2.zip) and frames [1](lab/play/Play-LAB-1.png), [58](lab/play/Play-LAB-58.png), [340](lab/play/Play-LAB-340.png)
