# Hero and agent review — Wii Check and Project+ Play

Review [draft PR 6](https://github.com/seiiimy/brawl-online-wii/pull/6) on `fix/wii-update-status-usb` against `crossplay/input-session`. Code tested at [97fba16](https://github.com/seiiimy/brawl-online-wii/commit/97fba16cb2554dde0d6cf261c683dfb65de511ca). Compare any newer commits before carrying results forward.

**First priority is the black screen after Play.** The player reaches the Project+ menu, selects Play with Brawl on USB and gets a persistent black screen. They remember successful boots before Check 10. The exact installed launcher, USB layout and first failing build remain unknown. Track the red border reported on exit separately until reproduced. No evidence yet establishes a Check 10 regression or a hardware fix.

## What to review first

1. Read [USB incident history](USB-PLAY-CHECK.md). Identify the installed launcher and loader by hash, the actual game region, available GCT regions and configured load method. Avoid changing the player's installation to collect a baseline.
2. Review [test_play.py](launcher-ui/test_play.py) and [prepare_play.py](launcher-ui/prepare_play.py) side by side. The latter generates an **optional** main.cpp for a disposable build. Neither the graphics overlay nor an ordinary checker update installs it.
3. Review [trace design and privacy](launcher-ui/PLAY-TRACE.md) independently. Verify the receiver contract before any deployment. Keep Game 3, SDK, signing, workflows and the hosted publisher unchanged. This draft is for review only.

| Observation in host tests | Candidate behavior | Still unknown |
| --- | --- | --- |
| Play can shut WPAD down twice | BootHomebrew owns Play shutdown | Whether this affects physical controls or boot |
| Negative IOS reload still reaches handoff | Request system menu on failure and stop handoff | Actual IOS result and safe recovery on console |
| Truncated loader can reach header handling | Validate length and seek, avoid repeated texture cleanup on failure | Integrity of the installed loader |
| A partial read can appear successful in the trace | TraceHooks.h records ReadFailed | Whether the real loader uses the instrumented path |
| Multiple regional GCT files can prioritize RSBP01, RSBJ01 or RSBK01 over RSBE01 | Selection unchanged pending evidence | Region actually selected on the affected SD |

## Reproduce on a host

Use Python 3 and a C++17 compiler. Follow [guarded tree preparation](launcher-ui/README.md) for the pinned LF upstream source at `a31931d19cb8becef0213c7296b027425e067d16` and `console/launcher.patch`. From the repo root, substitute the guarded source directory for SRC below. Use a fresh overlay directory. The harness defaults to g++, or append `--compiler zig c++` to the host tests.

```text
python launcher-ui/prepare.py SRC/Graphics overlay
python launcher-ui/test_shell.py overlay
python launcher-ui/test_settings.py overlay SRC/Patching
python launcher-ui/test_trace.py
python launcher-ui/test_play.py SRC/main.cpp SRC/Graphics
python launcher-ui/test_play.py SRC/main.cpp overlay
python launcher-ui/prepare_play.py SRC/main.cpp play-candidate.cpp
```

Both Play runs should reproduce 28 baseline cases and pass 34 candidate cases **per menu**. Baseline success includes reproducing the ignored IOS failure. The harness exercises real handler and argument code with synthetic files, mocked hardware and a stub replacing the final jump. Auto Boot shutdown is modeled separately. No real game, DOL execution, Wii linking, USB mount or TV output was verified.

## Other results from the host session

- Project+ overlay ran 3,600 frames with 1,952 inputs. Settings covered 81 combinations and rollback at each of four rename positions.
- Wii Check simulated transfer run covered 116 cases, with 39 completions and 77 expected fault rejections across 684 frames. Recovery checks included 38 interruption points across 17 resources. These are test outcomes, not field failure rates.
- Host checks passed for input mappings, media and load method, progress, recovery, installer metadata, icon parity and simulated meta.xml failure. Check the actual Homebrew Channel listing after relaunch. Verify the 128×48 icon, displayed installed version, preservation of bo-icon.bak and recovery on failed writes.
- Trace and receiver tests covered consent, bounded queue, offline retry, acknowledgements and framing. See [worker tests](worker/test_worker.mjs) and [companion tests](companion/test_console_check.py). No live upload is required for host testing.

## Physical comparison and decision

Use disposable copies with a known working backup. Keep the same console, drive, port, controller, loader, game, menu and settings. Cold boot each time. Record each run separately.

1. Start directly from Homebrew without opening Wii Check. Compare guarded Play with the candidate using the same load method. Repeat with Auto and USB, changing one variable per pair. If a known working older launcher exists, record its hash and repeat as a control.
2. Repeat after opening and exiting Wii Check. Note whether the exit itself hangs or the failure begins only after Play. Check HOME/START and a second launch. Test the redesigned menu separately after isolating the boot path.
3. If available on a test build, compare Brawl USB Test, which bypasses the launcher menu. A successful bypass narrows investigation to differences between the paths. A failed bypass still needs investigation of loader, files and USB. Neither result alone proves the cause.
4. On a separate diagnostic copy, inspect the last recorded stage and fresh debug category on the next Wii Check start. Keep networking out of Play. Upload only with separate explicit consent. Do not share raw logs, personal paths or identifiers. A missing trace or a handoff marker cannot prove that the game ran.
5. If the candidate improves boot, isolate shutdown, loader checks and IOS handling in separate builds before assigning cause. If it fails, preserve the results and return to the known working copy. Do not delete regional files or use Project+ Update as a repair step.

Record one row per run and return the comparison to the PR.

| Build / hashes | Direct or after Check | Menu / method | Game ID / GCT regions | Last stage / IOS result if known | Reached playable game? | Exit / retry |
| --- | --- | --- | --- | --- | --- | --- |
| Pending | | | | | | |

Keep the PR in draft pending physical evidence, separate receiver and launcher review, and an agreed recovery path. No release, migration or deployment is part of this handoff.
