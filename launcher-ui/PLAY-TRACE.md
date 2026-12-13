# Opt-in Project+ Play diagnostics

This is a separate diagnostic build for the physical USB investigation. Wii Check 15 and the installed launcher do not include this feature. Do not put this build on a working card or replace the stock hash pins. A diagnostic boot.dol will be identified as changed and will not qualify for normal game updates. Use a disposable copy.

## USB comparison without removing the SD

The checker candidate can create a separate Brawl USB Test entry on the Wii. It needs a verified installation, one unambiguous US USB image with matching part sizes, no disc present and enough SD space. In Reports select 2 / Y when the prompt says Add USB Test + logs. This opts into stage reporting, records a local baseline and copies the user's pinned loader into a new app folder. It leaves Project+ and the game drive alone. No trace launcher build is needed for this route.

Open Brawl USB Test from Homebrew. It requests RSBE01, the Project+ codes directory and debug output using the [pinned launcher arguments](https://github.com/iGlitch/BrawlModLauncher/blob/a31931d19cb8becef0213c7296b027425e067d16/Launcher/source/main.cpp). Compare with Play on the same drive and port. A successful direct boot narrows the investigation to differences such as ID selection, mount state and loader handoff. It does not prove which difference caused the failure. The loader may update sd:/debug.txt. Reopen Wii Check after restarting.

The checker classifies new content in the last 64 KiB of sd:/debug.txt, ignoring an unchanged prefix when the file grows. It cannot attribute a shared log to a specific program. Hints 8 through 13 mean new content, USB or mount error, IOS error, image or partition error, file I/O error, and other error respectively. They are keyword matches, not boot results. Identical log tails of the same length, missing logs and files over 16 MiB yield no new upload. No log text or file fingerprint leaves the SD. Turning reporting off stops collection but leaves the test app and local debug file in place. The separate entry still requests local debug when run.

Run `python console/run_usb_probe.py` on a host. On physical hardware verify that Homebrew passes the arguments, the loader honors USB selection, and a new debug file appears before relying on this probe. The ordinary launcher is unchanged.

## Optional instrumented menu build and review

1. Prepare the pinned guarded tree as described in README.md. Run `python launcher-ui/trace_launcher.py path/to/Launcher/source/Graphics trace-out` before applying any UI overlay. Use the three generated files together in the disposable Graphics folder instead of applying the optional UI overlay.
2. Pass `-Wl,--wrap=fopen,--wrap=fread,--wrap=fclose` to the final launcher link. Verify the map and actual call sites on the target. Only calls through these C functions are instrumented. Other APIs or calls after SD teardown can leave an earlier marker. No online connection runs in the launcher.
3. Test with `python launcher-ui/test_trace.py`, `python console/run_update_screen.py` and `node test_worker.mjs` from worker/ for the last command. Review the receiver before any deployment. A merge to the shared base publishes checker changes automatically but does not deploy the worker or launcher.
4. In the candidate Wii Check open Reports with B, then press 2 / Y to opt into Play logging separately from tester reports. Toggle again to disable and clear recognized pending sessions. Old tester consent alone never enables Play logging.
5. Open the diagnostic launcher. If Play hangs, return to Wii Check after restarting. It sends pending stages on startup unless the checker needs a restart first. Record the receipt suffix and compare the latest Play entry in REPORTS. The display shows the last attempted submission. Pending entries are retried on the next startup.

## Reading the last observed stage

| Code | Last evidence |
| --- | --- |
| 1 | First main menu load |
| 2 | Play selected |
| 3 | Menu unload started after Play |
| 4 | Attempt to open loader.dol |
| 5 | Open returned null |
| 6 | At least one loader read returned data |
| 7 | Loader read encountered a stream error |

A session can end normally at any observed stage. Stage 6 cannot establish that the full file loaded, IOS reloaded, the handoff completed or the game started. Menu bypasses and Auto Boot are outside this probe. Compare a successful launch under the same configuration before drawing conclusions.

## Data handling

The SD holds at most eight pending attempts as play0.trc through play7.trc under apps/brawl-wii-check. A full queue skips new attempts. The launcher appends only stage numbers to a fixed header with a per-attempt receipt. The checker sends the last stage, protocol version and receipt through the existing authenticated transport. Only a verified matching response clears a pending record. Invalid files are left alone. The worker stores the stage, protocol version and receipt time under a play- key for seven days. No file contents, paths, free text or stable device identifiers are sent. This does not change platform-level request logging.
