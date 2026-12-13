# Opt-in Project+ Play diagnostics

This is a separate diagnostic build for the physical USB investigation. Wii Check 15 and the installed launcher do not include this feature. Do not put this build on a working card or replace the stock hash pins. A diagnostic boot.dol will be identified as changed and will not qualify for normal game updates. Use a disposable copy.

## Build and review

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
