# Brawl Online Wii agent instructions

The shared release branch is `crossplay/input-session` in `seiiimy/brawl-online-wii`.
PR #3 is merged. The original PC, signing key and local Wii compiler are no longer
part of normal checker publication. The old HERO-PR3.md signing checklist is history.
[PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) shipped in Check 11.
[The first successful hosted run](https://github.com/seiiimy/brawl-online-wii/actions/runs/49059872269)
published Check 12. Clients on 10 or earlier receive 11 before the latest build.
Dolphin verified the live 10 to 11 to 12 upgrades, reboot and exact Game 3 bytes.
See [Hero handoff](HERO-HANDOFF.md) for the verified Check 16 release and outstanding hardware tests.
Use [USB-PLAY-CHECK.md](USB-PLAY-CHECK.md) for the open physical USB issue.

1. **Sync.** Run `git status -sb`, `git fetch origin`, and inspect incoming commits.
   Preserve pending edits. With a clean checkout switch to the shared branch and
   run `git pull --ff-only origin crossplay/input-session`. If contributions have
   diverged, integrate both sets of commits. Never reset or force-push.
2. **Publish.** Test the requested edits, commit just the relevant files, fetch
   again and rebase unpublished commits onto `origin/crossplay/input-session`.
   Resolve overlapping changes with both authors' work intact. Run
   `git push origin HEAD:crossplay/input-session`. Seimy and Hero can also merge
   a reviewed PR into that branch. A push changing console sources, sparse_undo.h
   or the publish workflow triggers Publish Wii. No manual version bump needed.
3. **Verify.** Run `gh run list -R seiiimy/brawl-online-wii --workflow publish-wii.yml --branch crossplay/input-session --limit 3`
   and `gh run watch RUN_ID -R seiiimy/brawl-online-wii --exit-status`. Match
   the commit SHA, live byte check, and release tag. If a newer push superseded
   the run, verify that newer run. Never claim an upload is live from Git alone.

A failed build leaves the previous release active. If the last GitHub attachment
step fails after the live check, inspect the service version before retrying.
Do not regenerate keys or re-upload old checker packages. Older clients keep Game 3. For a gameplay release put the tested interactive
player build at gameplay/PPOnline.rel on the shared branch. The same workflow
signs changed gameplay bytes, publishes them to compatible checkers, and
compares the live response before creating the release. A source-only change
does not publish a game. Keep staging builds outside gameplay/. Windows setup
and cloud worker deployment remain separate. The current preview tests menus.
Keep Melee and Walter changes out of this repository.

## On the console

1. Open Homebrew Channel > Brawl Online Wii Check online. Leave SD and USB in.
2. Wait for automatic checks. Press minus on Wii Remote or L on GameCube to retry.
3. If updated, press HOME or START and reopen the same app. Repeat until current.
   Read the build on the checker screen. The Homebrew label can be older.

Do not press Project+ Update. Plus or Z is optional stock launcher repair.
If the USB game is missing, capture the checker screen and selected load method.
Do not format, replace custom files, or assume a different image is needed.
