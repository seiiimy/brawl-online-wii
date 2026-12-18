# Sustained capture in Brawl Online Wii

Brawl Online and its launcher are Sarahkittyy's work. This emulator
experiment builds on Seimy's Wii work. It uses a temporary Wii plugin and
the separate desktop Wi-Fi patch on disposable profiles.

## Reproduction

Run the two commands in [MIXED-CAPTURE.md](MIXED-CAPTURE.md) against this
revision. The longer test uses the same flags. The original seven-frame
measurement is reproducible at 34fb7d0. Normal builds omit the probe.

Each window captures 64 consecutive game ticks with **seven** history slots.
The log field `depth` counts captures since the window began. The retained
history never exceeds seven. The checker requires milestones 4, 6, 7 and
every multiple of eight through 64, including all due milestones in a
partial last window. The bytes field records peak space used. A capture
error fails the run separately from input and fighter comparisons.

### Failures and changes

The first run rejected capture 23 in the third window. The ring still
had 241,015 free bytes. Replacing the page hash with a permutation made
the three-bucket assignment unique for every page in the layout, but a
second run rejected capture five in that window. Unique assignments alone
cannot guarantee recovery when several pages change together.

When fewer than 135 of more than 1,024 pages changed during warmup, the
current probe uses some of the spare mirror space for 24 parity buckets
per bank instead of 16, if capacity permits. Both configurations reject
ambiguous recovery. The threshold is empirical.
The longer three-bank test stopped on six unresolved pages with
112,982 bytes still free. The new layout spreads each page across
four banks. Four is not a guarantee of recovery. The probe rejects
unresolved sets and nonzero residual parity. The new REL requests
515,500 bytes in stress mode. The 736 KiB journal is allocated separately during a window.

### Offline verification

The optional `--sliced-resources` argument to `tests/snapshot_pressure.py`
uses the same heap order, four interleaved scan groups, two-tick spacing,
chunk size, selection margin and parity layout as the match probe. It
checks both input branches against all tracked regions before rewind.
The PowerPC timing test also counts the probe's descriptors and padding.
Keep all raw snapshots local.

To reproduce the longer stress test, also set WII_SPARSE_STRESS=1 and use
`--sparse-stress` instead of `--sparse-audit`. The checker requires 256
captures at each complete window and rejects missing intermediate records.

Run these from PPOnline using the offline fixture environment described
in [COMPACT-REPLAY.md](COMPACT-REPLAY.md).

```
python tests/snapshot_pressure.py --powerpc --trim-resources --sliced-resources --attack --held --offline-replay 7 BF.json --samples 7 --chunk 64
python tests/snapshot_pressure.py --powerpc --trim-resources --sliced-resources --versus mario marth final_destination --second-port --attack --held --pending --offline-replay 7 FD.json --samples 7 --chunk 64
```

The held Marth test exhausted the original ring on the sixth capture.
The probe now estimates seven-entry demand before the initial wrap and
can switch from two copies of the parity banks to one.
It first normalizes the current parity, then extends the ring backwards.
At less than 24 KiB remaining after seven captures, the same fallback
can occur even after the ring wraps. When the newest bytes wrap to the
front of the ring, the prefix slides to the new origin while the suffix
stays in place. The tests cover both possible
buffer orientations, immediate rewind, repeated wrap, oldest valid frame,
one frame too far, rejected collisions and sentinel words on both sides.

With the latest code Fox/Samus on Battlefield restored seven committed
frames, using 680,658 bytes. Capture peaked at 9.76 ms and restore took
10.20 ms. Mario/Marth on Final Destination used six committed entries
and one pending input. Storage reached 744,929 bytes, capture 17.02 ms
and restore 23.74 ms. Both tests compared 14 images against the full
tracked regions, corrected an actual held input and agreed through eight
additional game ticks. The second case already exceeds 16.67 ms without
rendering, networking or catch-up simulation. These are isolated emulated
tests with host assistance, not live networking or physical Wii timings.

## What passed and what failed

Current stress REL 0717a904 passed Unranked, including four complete
256-capture windows. Both Direct/Friends games had matching gameplay but
each rejected one window with 36 unresolved pages. This remains a
read-only experiment. Keep the confirmed-input mode and leave live
rewind disabled. The longest capture in one Direct window took 21.83 ms
before any game execution or replay. This is over a 60 Hz frame budget.

The earlier 12731908 stress REL passed three complete games with 13 full
windows plus three partial windows. It lacked late ring expansion. The
64-tick and 256-tick results are separate. See [RING-CAPTURE.md](RING-CAPTURE.md)
and [ring-capture-results.json](ring-capture-results.json) for failures,
measurements and the offline comparison. No user installation changed.

The sessions array contains the 12731908 Direct/Friends pair and Unranked
game with 4,897 compared inputs and 9,782 fighter checks. The desktop
plugin was the separate candidate with the Wi-Fi patch. Midpoint hints
helped in the Direct pair, with 169 misses compared to 284 for repeating
inputs. Both predictors missed 128 in Unranked. Early sampling was active.
The relay dropped 525 packets. Waits after startup reached 47 ms.

The beforeReclaim array records a separate 64-tick build with 960 captures
across 15 windows. The additionalTrials array records shorter summaries of
the other runs, including the latest 0717a904 stress build. A reason of 2
means no additional page could be isolated, 3 means leftover parity and 4
indicates packing failed. The first diagnostic builds lack reason codes.
The 363f832e Unranked run originally used a 64-tick checker against the
longer trace. Its original local report failed. The stored 256-tick trace
was checked again with the stress checker and passed.

The pressure section comes from `python tests/parity_pressure.py`. It
measures only the mapping for 2,000 deterministic samples per size,
placement and width. For 48 scattered changes the 16-bucket banks rejected
1,336 sets and the 24-bucket banks rejected three. The wider layout costs
more memory. These counts do not predict game failure rates.
