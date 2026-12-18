# Compact rollback experiment

Sarahkittyy's Brawl Online gameplay regions guide the offline selection.
This test runs against a disposable Project+ 3.2.1 Versus match with
Fox and Samus on Battlefield. It requires the local harness, an authorized
Brawl copy and the same tools as the snapshot pressure test. It never
uses a player's account or a mounted card.

## Reproduce

In the upstream checkout with wii-native.patch applied, set BO_LLVM_BIN
to the bin directory of the pinned Kuribo LLVM toolchain. From
game-code/PPOnline with the existing offline Dolphin environment, run
each command separately. The JSON output names must be new.

```sh
python tests/test_sparse_undo.py
python tests/sparse_timing.py
python tests/snapshot_pressure.py --offline-replay 7 --sweep --trim-resources --powerpc first.json
python tests/snapshot_pressure.py --offline-replay 7 --sweep --trim-resources --powerpc --second-port second.json
```

The standalone timing command uses synthetic data. The two sweeps
use actual gameplay. At depths two through six, a host C++ process
does the rewind. At depth seven, another isolated Dolphin profile
runs the same code compiled for PowerPC, while the match is paused.
The two results must agree exactly. The PowerPC result is written
back to the paused guest and normal gameplay resumes with corrected
controls. The desktop comparison includes both fighters, game counters
and RNG for the correction window and eight additional ticks.

## Storage and correctness

The active game image represents existing game memory. SparseUndo
retains copies of pages changed between two neutral samples. Each
remaining page gets a checksum and contributes to three shared XOR
buffers. Subtracting the new image leaves a difference in each bucket.
A bucket with a single changed page identifies that page's delta. Remove
the delta from the other buckets and repeat. An ambiguous set or exhausted
arena fails the window. Repeated word runs in frequently changing pages
are stored once per transition with back references. The log holds up
to seven transitions. Restoring also updates the parity so the journal
can continue along the corrected branch.

The 736 KiB limit covers the journal object, page index, retained pages,
parity, temporary compression table and log. The harness keeps full-size
independent reference images on the PC to verify correctness. The limit
excludes emulator memory, the running game, stack, code and test transport.
The PowerPC probe now uses a separate address range per selected
span in simulated RAM. It inserts 256 guard bytes between spans and
checks all guards and all restored bytes. Complete pages are accessed
directly. Only pages crossing a region boundary require scratch space.
The timing includes copying those fragments before capture and after
restore. Storage includes the page table, span and fragment descriptors
and scratch. The harness still supplies samples to a separate process.
It does not measure reading live game pointers in the match plugin.

The first fragmented test stopped at the seventh capture. Coalescing
contiguous resource chunks within each heap and bounding the map to
72 spans and 1,536 pages reduced storage. The map is fixed before any
branch runs. The C++ regression suite checks 256 alignments, including
a page split into two nonadjacent regions, with external guard words.

The new page checksum folds eight words per multiply during parity
generation. A test identified a missed bit in the cold-page marker.
Folding before marking now passes all 8,192 single-bit changes on a
zero page. The hash remains probabilistic. The probe independently
verifies the entire output. Literal runs stay in local byte order and
the journal is never exchanged between machines.

The optional trim uses 8 KiB chunks of fighter resources and a 32 KiB
margin around warmup changes. All other selected ranges are retained.
For each speculative tick the independent full-image comparison rejects
any observed change outside that selection. The first two trim attempts
missed changes on tick two. Widening the margin fixed this fixture.
A warmup is insufficient evidence about later attacks, transformations,
items or stage loads. The checksum alone also cannot guarantee equality.
Run without --trim-resources and --powerpc for the full host scan.

## Interpretation

See compact-replay-results.json for the two final sweeps. Convert the
PowerPC time-base counts to emulated milliseconds by dividing by 60,750.
Capture and restore timings exclude host copies, Python, emulator transport,
the game's own execution and replaying fighter actions. They do not
measure retail Wii latency. Missing regions, effects and sound, prevention
of duplicate presentation and safe recovery on overflow are still open.
This code is isolated from matchmaking. The network plugin still waits
for confirmed controls. The earlier WordUndo baseline is reproducible
from commit 9c26170.

## Converted controller checks and a second matchup

The earlier 24 cases in compact-replay-results.json measured fighter
and RNG agreement. They predate the converted controller checks. The
current harness also compares each entire 64-byte game pad after
conversion, for both players on every tick. Read converted-pad-results.json
for the new runs, including the failing case. Do not count a clean memory
restore as success when any later field differs.

Run these as separate commands. The third reproduced the old failure
at 8f0800f and now checks the fix. A sweep uses PowerPC only
at the largest requested depth. The optional smaller journal uses one
parity bank of 66 pages and rebuilds parity during a second scan. This
trades time and tolerance for simultaneous changes for more log space.

```sh
python tests/snapshot_pressure.py --versus mario marth final_destination --small-journal --powerpc --trim-resources --attack --offline-replay 6 fd1.json
python tests/snapshot_pressure.py --versus mario marth final_destination --small-journal --powerpc --trim-resources --attack --second-port --offline-replay 6 fd2.json
python tests/snapshot_pressure.py --versus mario marth final_destination --small-journal --powerpc --trim-resources --attack --second-port --offline-replay 4 held.json
python tests/snapshot_pressure.py --powerpc --trim-resources --attack --offline-replay 7 bf.json
```

The six-tick attack script holds the wrong buttons for four ticks and
releases for two. Both ports passed, including eight subsequent ticks.
Peak storage was 749,969 bytes, leaving 3,695 bytes. The original two-bank
journal ran out of capacity during the fifth capture in a seven-tick test
of this matchup. The six-tick tests took 13.79 to 14.13 emulated ms per
capture and 11.31 to 11.37 ms to restore. No online use is enabled.

The original four-tick test held attack through the rewind. On the second
port the raw pad samples matched, but the game saw a stale A press on
the first tick. Action, motion and RNG diverged on tick two. Changing
the order of release changes the outcome. Neither the queue nor extra
P+ input regions alone fixed it. A future in-game resimulation needs
control of the converted inputs at consumption time. Adding neutral
ticks to an actual match would change the game and add delay.

## Held-input correction

Commit 8f0800f recorded the four-tick second-port failure on Final
Destination in converted-pad-results.json. The newer tests in
input-replay-results.json isolate two causes. With frame-indexed
controller slots alone, Marth still started an item throw on tick two.
Restoring the game module alone fixed the action and RNG, but left a
button mismatch on ticks one through three. Combining the two changes
passed the same test with A held and X as the correction.

The offline probe follows Sarahkittyy's ReadModuleSections in
core/src/Rollback/GameplayRollback.cpp. It checks the OS module
list and accepts only the expected 36,072-byte BSS of module 27,
section 6. The previous snapshot omitted that region. The live mapping
must match before and after each branch. This check is specific to the
tested build. The probe does not restore executable sections.

The controller samples are collected before branching. The only inputs
from calibration are the frame IDs and controller slots. As in Sarahkittyy's
game_pads test harness, both clean runs, the divergent run and replay
use the same game-loop hook. Every delivered slot is checked against
the requested sample. The harness independently compares converted game
pads, fighters, counters and RNG. This is a desktop test of how the
Wii path must drive the game. These calls cannot run on a console.

Use --held to keep the incorrect input active until correction. In attack
tests the harness checks the A and X bits in the last input samples.
Without --held, tests of five or more ticks release the incorrect input
two ticks before rewind.

```sh
python tests/snapshot_pressure.py --versus mario marth final_destination --powerpc --trim-resources --attack --held --second-port --offline-replay 4 four.json
python tests/snapshot_pressure.py --versus mario marth final_destination --powerpc --trim-resources --attack --held --small-journal --pending --second-port --offline-replay 7 seven.json
python tests/snapshot_pressure.py --powerpc --trim-resources --attack --held --offline-replay 7 battlefield.json
```

With --pending the correction arrives after simulation of the last
tick and before its delta is appended. The journal has retained six
transitions for a seven-tick test. It recovers the previous image from
the live seventh image using the retained hot pages and cold parity.
The digest of that intermediate state must match. It then undoes
the older six transitions. The restore timing includes gathering
the last image's boundary fragments and recovering the intermediate
state. The capture array contains six measurements. If no correction
has arrived, this path cannot retain seven committed deltas. A journal
failure invalidates the working image. Keep this test outside live play.
