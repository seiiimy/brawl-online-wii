# Project+ 3.2.1 disc crossplay tests

## Scope

These tests boot a disposable FAT32 image of the official Project+ Wii Lite
release in stock Dolphin 2609b with a local NTSC-U Brawl disc. The opponent
is a desktop client with the separate desktop-wifi.patch test plugin.
The Wii and desktop game keys are computed independently from their actual
launcher and codesets. They differ. Never label a Wii build with a desktop key.

This is a controlled test environment. Use only the temporary loopback
account service, matchmaker, file mailer and private profiles. The Windows preview 9
includes a separate non-staging plugin. The vWii release contains neither
module.
The staging module reads a disposable identity on its temporary image.
Do not use a personal account or put bo-test.bin on a user's SD.
A secure production login and production matchmaking are still open.

## Reproduction

Use the isolated staging toolchain from CONTINUATION.md with WII_NATIVE=1
and WII_STAGING=1. Disable all replay and capture experiments. Set
BO_WII_DISC_IMAGE to a clean raw FAT32 image with the official Wii 3.2.1
apps and Project+ folders, BO_COMPANION_DIR to the companion directory,
PPHARNESS_PLUGIN to the resulting REL, and the existing stock Dolphin and ISO
variables. Use a new output directory every time. Run serially from PPOnline.

    py -3.12 tests/wii_disc_boot.py IMAGE BASE --baseline --press --seconds 32
    py -3.12 tests/mixed_matrix.py DIRECT --wii-disc --private-bridge --desktop-test-rel DESKTOP_REL --full-set --classic --check-companion --approach --stop-on-native-fault --stages 5 --desktop-host --friends --jitter --lose-sync --wii-delay=-2 --rematch
    py -3.12 tests/mixed_matrix.py UNRANKED --wii-disc --private-bridge --desktop-test-rel DESKTOP_REL --full-set --classic --check-companion --approach --stop-on-native-fault --stages 45 --jitter --lose-sync --wii-delay=-2 --rematch
    py -3.12 tests/disc_evidence.py DIRECT BASE/user/Logs/dolphin.log
    py -3.12 tests/disc_evidence.py UNRANKED BASE/user/Logs/dolphin.log

The generic matrix retains a failing status on *any* unresolved memory
warning. The disc report separately compares exact access descriptions,
addresses, instruction addresses and occurrence counts to the clean launcher.
It rejects new warnings, plugin-time warnings, missing reports and incomplete
account or gameplay evidence. A matching baseline is neither a fix nor proof
of safety. The stock run here had 120 warnings across 26 distinct messages.

## Observations

* 04 stopped at a modal Dolphin read warning. 05 connected before the
  opening movie finished and the PC left the lobby before play. The fixture
  now waits for a menu that can reach online character select.
* 06 was an Unranked game with 3,230 matching fighter checks. 07 lost the
  emulated Classic Controller at the disc launcher transition. 08 completed
  Direct and a rematch on GameCube. 09 repeated this on Classic after adding
  a Wii Remote button to the simulator to reconnect it. A real controller
  still needs a real reconnection test.
* 10 signed in through the companion but Tk cleanup crashed the test process
  during the rematch. 11 could not bind the leftover local database port.
  The login UI now runs in a child process that exits before emulator threads
  start. The account secrets use private pipes. No credentials in arguments.
* The test bridge uses separate loopback addresses and fixed source filters.
  It exercises the Wii socket and handshake under delay, drops and reordering.
  This does not test an external router, Wi-Fi, USB Ethernet or a physical Wii.
* Character selection and starts are scripted. The desktop submits its own
  game report, and the test process uses the Wii result after play to verify
  history, badges and duplicate handling. The console still needs its own
  report transport. No Ranked searches. No public accounts.
* GC age collection is a separate WII_GC_AGE_TEST=1 build, incompatible with
  the capture trials. In 03 the 1,347 readings had median, p95 and p99
  upper bounds of 14, 15.5 and 16.5 ms at both consumption and submission.
  There were 166 reused readings and 212 publications between selected samples.
  This only measures postprocessing to use. No SI rate change or latency claim.

See dec12-results.json for sanitized runs. Keep logs, card images, disc,
profiles, backup contents and account data out of version control.

## Account sign-in through results

Tests 12 and 13 use the same Wii REL 0d65893b and desktop test REL
62d88d9b. Each pair used fresh local signups, verified test email,
separate concurrent PC and game sessions, and actual companion sign-in
buttons. The test runner hands the temporary game identity to the emulator.
A console does not log in autonomously in these runs.

| Staging mode | Games | Fighter checks | Inputs compared | Early inputs taken | Worst wait after start |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct via Friends | 2 | 5,406 | 2,707 | 2,402 | 46 ms |
| Unranked | 2 | 5,916 | 2,962 | 2,591 | 44 ms |

All checked frames matched, including RNG. Both companion history views
matched and the PC sessions survived logging out of the game. The strict
matrix still reports failure because the unmodified Wii launcher triggers
the same 120 warnings. The separate disc check passed both runs. These
results concern local staging only, with no physical hardware or public
matchmaking. Early input delivery is distinct from Wii simulation rollback.

## Experimental live correction on the Wii disc path

[Filtered records](rollback-disc-results.json) cover a failed rematch in
predict-08 and the next two runs after clearing speculative state between
rounds. The test includes dormant Effect heap pages in the capture range.
The 3 MiB logical range shares the existing 736 KiB budget. Checkpoints skip
confirmed inputs and prediction stops on the last stock or near timeout.

| Staging mode | Games | Predictions | Live corrections | Fighter differences | Pad differences |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct via Friends, Classic | 2 | 189 | 7 | 1 / 5484 | 0 / 2746 |
| Unranked | 2 | 405 | 21 | 0 / 6272 | 0 / 3140 |

Direct round one had 1% damage on Wii versus zero on desktop at tick 1097
for port 1. Both showed 1% at 1098. Keep the mismatch open. Neither run
had an RNG difference. The separate stock boot comparison passed for
Unranked. Both strict matrices remain red. Peak measured correction time
reached about 15 ms in emulation before normal simulation. Prediction remains
test-only. These paired Dolphin runs used local accounts, the private
desktop bridge, scripted controls and the Wii Lite disc path. They do not
verify retail Wii speed or interoperability with an unmodified PC.
