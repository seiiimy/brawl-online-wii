# Hero and agent handoff · December 14, 2026

**Verified release at cutoff: [Wii Check 18 / Game 3](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c18).** [Full timeline with original commit titles, test results and hashes](HERO-HANDOFF.md). The earlier Check 16 handoff is preserved below. The original Actions link verifies Check 12.

- [Check 17](https://github.com/seiiimy/brawl-online-wii/actions/runs/49182916955) added the optional Brawl USB Play shortcut, separated disc and USB handling, and updated the standalone Play generator. Compare the shortcut with normal Project+ Play using one complete US USB copy, no disc and a verified loader on a test card. The shortcut skips the launcher menu. It does not enable automatic Play reporting.
- [Check 18](https://github.com/seiiimy/brawl-online-wii/actions/runs/49194631069) verified the checker and Game 3 bytes. The publisher now supports a separately signed future gameplay module. Keep staging assets out of gameplay/ and preserve Game 3. See [AGENTS.md](AGENTS.md).
- Local retest on 2007593 passed screen controls, 18 transfer cases, and 28 baseline plus 40 candidate Play runs per menu. The jump is simulated. Physical USB boot and the red border on exit remain open.
- [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) is a conflicting draft at cutoff. Preserve Hero’s USB shortcut and disc handling when reviewing the optional diagnostic flow. Review the receiver and consent separately before deployment.

# Seimy’s handoff for Hero and his agent, December 13, 2026

English translation of [Seimy’s original](HERO-HANDOFF.md). The release information below describes her handoff at Check 16.

## Priority

Isolate the black screen after selecting Play with Brawl on USB. The Project+ menu opens. The player remembers it working before Check 10. We still need to identify the first failing change. Record the red border when leaving Wii Check separately.

## Published work

| Reference | Result |
| --- | --- |
| Shared branch | `crossplay/input-session` |
| [Wii Check 16](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c16) | [PR #7](https://github.com/seiiimy/brawl-online-wii/pull/7), [published code](https://github.com/seiiimy/brawl-online-wii/commit/a2e9038764149e1deb0b62d4e2afc0159c796ab2) |
| [Publish Wii](https://github.com/seiiimy/brawl-online-wii/actions/runs/49160598994) | On December 13 the publisher compared the live bytes with the generated package and confirmed Game 3 was unchanged. |
| SHA-256 of checker.bwc | `c5928b3f18795ff0d1fe321be5f3f5fdb1cd5f7018fcd39c01c4eaed7e7dfccd` |

Check 16 includes a single-column menu, download progress and verification. It updates icon.png and meta.xml on startup and after a verified update. When applicable, the previous icon stays in bo-icon.bak. The PC installer has its own version. Companion 16 is a separate release.

Open Homebrew Channel → Brawl Online Wii Check while online. Leave SD and USB attached. If prompted, exit with HOME or START and reopen until current. Press minus or L to check again. Read the version inside Wii Check and then check the Homebrew listing. Avoid Project+ Update during this test.

## Under review

[Draft PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) on `fix/wii-update-status-usb` preserves the experimental work. See the [technical guide](https://github.com/seiiimy/brawl-online-wii/blob/fix/wii-update-status-usb/HERO-REVIEW.md) and [report design](https://github.com/seiiimy/brawl-online-wii/blob/fix/wii-update-status-usb/launcher-ui/PLAY-TRACE.md). Seimy requested keeping the draft open and avoiding a separate republication of the menu.

- Check 16 leaves the launcher, USB test button and Play reporting out of the update. The Play candidate builds separately. The publisher does not deploy the worker or PC installer.
- Host simulation reproduced duplicate WPAD shutdown, transfer to the loader after IOS reload failure, acceptance of a truncated loader and classification of a partial read as successful. The connection to the hardware failure is unknown.
- With several regional GCT files, selection can favor a different ID over RSBE01. Record the actual region and selection without deleting files.
- Sending stage reports requires separate consent. Review the receiver separately. Keep full debug files, paths and identifiers local. Preserve offline use.

## Review order

1. Read [AGENTS.md](AGENTS.md), inspect local changes, preserve them and fetch origin. Compare the draft with the shared branch. Follow [USB-PLAY-CHECK.md](USB-PLAY-CHECK.md) and the technical guide.
2. On a TV verify the menu, both controllers, percentage display, restart, version and Homebrew icon. Host tests covered navigation, updates, rollback and 18 downloads, including 12 expected rejections.
3. Compare direct Homebrew launch with launch after leaving Wii Check on a test copy. Keep the port, drive and controller constant. Test USB and Auto separately. Record launcher and loader versions and hashes before changing anything.
4. Compare the guarded build and candidate with the same menu. Each menu had 28 baseline cases and 34 candidate cases. The final handoff was simulated. The affected console still needs a physical gameplay test.
5. Record results on the PR. Review boot code, receiver and installer separately before release. Keep Game 3, SDK, signing and workflows unchanged for this comparison.

| Build and hashes | Direct or after Check | Method and region | Last stage | Reached game | Exit and retry |
| --- | --- | --- | --- | --- | --- |
| Physical Wii pending | | | | | |
