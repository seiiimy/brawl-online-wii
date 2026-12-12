# Brawl Online Wii capture experiment

Brawl Online and the desktop launcher are by Sarahkittyy. This work uses
Seimy's Wii changes and Sarahkittyy's Brawl Online data layout. It remains
an emulator development test. Keep this build off user cards.

## How to repeat the measurement

Use the temporary stock Dolphin and test desktop environments in
[DESKTOP-WIFI.md](DESKTOP-WIFI.md). Build the Wii patch with
`WII_NATIVE=1 WII_STAGING=1 WII_SPARSE_AUDIT=1`. Use a clean build directory.
This compile option removes the synthetic network exercise to save memory.
It accepts only mixed fixtures and excludes the larger legacy fighter heap
audit. Normal staging retains both of those older tests.

In PPOnline, with the temporary services running, point PPHARNESS_PLUGIN at
this test REL. Use a new folder for each run. Keep raw logs local.

```
python tests/mixed_matrix.py OUT --desktop-test-rel DESKTOP_TEST_REL --full-set --classic --check-companion --approach --stop-on-native-fault --stages 45 --wii-delay=-2 --sparse-audit
python tests/mixed_matrix.py OTHER_OUT --desktop-test-rel DESKTOP_TEST_REL --rematch --classic --check-companion --approach --stop-on-native-fault --stages 5 --desktop-host --friends --jitter --lose-sync --wii-delay=-2 --sparse-audit
```

## What this proves

The probe samples the Wii side during actual controlled mixed play. Starting
at tick 230 and every 300 ticks after, it reserves 736 KiB from Network,
checks the heap table and module, compares four groups of resource chunks
two ticks apart, maps selected data and starts the journal at tick 240.
The probe copies boundary fragments into its own scratch space. It has no
call to restore or scatter changes into gameplay. A failed probe releases
its memory and lets play continue. The matrix rejects failed, malformed,
out-of-order and missing capture records, including those from a rematch.

The selected image includes fighter instances, System, selected static
ranges, counters, raw pads, the verified sora_melee BSS and changing resource
regions with a four-chunk margin. The resource selection is empirical.
A later change outside the selected regions can escape detection. The
independent offline replay comparison is still needed for coverage.

The first build asked for 519,876 bytes and faulted before gameplay. After
removing the separate synthetic exercise, a 514,060-byte build finished
Unranked with matching samples but rejected four of five seventh captures.
The 514,252-byte version with narrower parity tables and unrolled loops
passed all five windows in Unranked. Its single-group setup peaked at
23.24 ms. The current four-group probe asks for 514,540 bytes.

The four-group read-only capture probe passed 19 of 19 seven-frame windows
across Unranked and Direct/Friends, each with a rematch. In four games,
6,131 input comparisons and 12,246 fighter checks agreed. The Direct
relay dropped 483 packets. Network waits after startup reached 50 ms.
Midpoint hints reduced prediction misses from 472 to 194 in the recorded
comparison. The Wii still waited for confirmation before gameplay.

Peak capture cost was 10.60 ms in emulation. The heaviest scan group took
5.66 ms, layout and warmup 2.48 ms and initialization 11.60 ms. The largest
observed use was 728,754 of 753,664 bytes. The desktop was the separate
test build with the Wi-Fi menu patch. No live Wii rewind was attempted.

[Sanitized results](mixed-capture-results.json) include REL hashes, packet
counts, per-game comparisons and the capture milestones. Timebase fields
use 60,750 ticks per millisecond in this emulation. Peak is the longest
individual capture so far in that window. Scan is the slowest resource
group, build covers mapping and warmup, and init starts the ring. They
occur on separate frames. These costs exclude rendering, network waits,
simulation and resimulation. The bytes column accounts for reserved space
and used log bytes within the allocation. Rebuilding with the probe off
produced the original staging REL byte for byte (SHA-256
`0ab1245a004fa7468836fa0368699d6faf23d130c1a1a5b096ee9c0b2709c977`).

## Remaining work

The Wii side waits for confirmed inputs. Only the desktop peer rewinds
during these games. The next measurements need sustained capture over ring
wraps and comparison to a full offline image for the same resource schedule.
Before any live correction, verify the simulation boundary, replay of held
and changed inputs, suppression of duplicate effects, recovery from overflow
and parity failure, and time for catch-up within a frame. No real console,
public queue, production login or ranked session was used.
