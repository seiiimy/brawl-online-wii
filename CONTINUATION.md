# Brawl Online Wii development checkpoint, December 12 2026

This is a development checkpoint. Online play is not ready for a retail Wii.
Brawl Online and its desktop launcher are Sarahkittyy's work. This port builds
on Sarahkittyy's brawlonline.net and Seimy's Wii code. Keep their credits and
upstream licenses in all UI, patches, documentation and releases.

## Product goal and boundaries

- Crossplay between an actual Wii running Project+ and an unmodified Brawl
  Online desktop opponent. Native 1v1 Direct, Friends/invites and Unranked.
  Never create Ranked tickets. Use only isolated test accounts and controlled
  opponents. Keep Seimy's credentials and existing local profiles untouched.
- Low latency over Ethernet, Wi-Fi and tethering. Match upstream early input,
  midpoint suggestions, prediction, subframe timing and real fighter rollback.
  Measure performance, stalls and desyncs. A controlled simulation or two PC
  clients do not establish Wii and desktop interoperability. No zero-lag claim.
- Easy account creation, email verification, login and logout. Shared stats
  between PC and Wii and independent concurrent signed-in sessions. Honor
  the upstream single active presence/search policy. Do not displace the PC
  session silently. Carry the same user into rematches and new opponents.
- The first-time setup should work via the companion or the desktop launcher.
  Support the correct Project+ build, Lite and Full, disc, USB and hackless
  where applicable. Prefer phone or browser pairing without typing passwords
  on the Wii. Mirror the Windows experience using the upstream open source
  launcher components. Give Sarahkittyy visible attribution. Use approved
  branding and assets. No disc images, private data or login profiles in Git.
- Later boots should support automatic verified updates, rollback to the last
  working build and opt-in sanitized diagnostics. Wii history badge and optional
  launcher changes should be ready for Sarahkittyy's review as separate patches.
- Seimy is the lead developer. Send accurate progress to her and the owner
  through the single existing Walter instance. Keep development checkpoints
  distinct from a finished release. The other session owns Walter and both
  Melee projects. Never start a second bot.

## Start here after compaction

### December 12 at 14:53 Phoenix

Start with [preview 9 and the verified updater](UPDATES.md). The new
companion ships an opt-in non-staging module built on Sarah's f42d8f0 plus
the Wii overlay. The upstream checkout elsewhere remains pinned to 8a80bbb.
All four patches apply at f42d8f0. The updated game module linked on boot
in Dolphin. Match results below used earlier staging builds. Re-test the new
waiting room and task-ID changes before claiming interoperability.

### December 12 at 14:39 Phoenix

The [setup preview 8](companion/BACKUPS.md) Windows app checks the Wii
Check version marker before pairing. A user already paired with Wii Check
2 can replace just the Windows app. Read [console tests](console/README.md)
for the signed LAN updater and [disc tests](DISC-TESTS.md) for the separate
experimental game plugin. There is no game plugin in the installer.

The latest local Unranked rematch pair completed with 21 live corrections.
Direct via Friends completed with seven but diverged for one damage sample.
Investigate port 1 offscreen damage timing at tick 1097 of predict-09.
Retain the strict gate. Measure real hardware cost before enabling prediction.
Production identity handoff, unmodified desktop interoperability, native
result reporting, updater integration for gameplay and retail tests are open.
Opt-in checker logs remain on paired PCs. Never send pairing keys or profiles.

### December 12 at 14:21 Phoenix

Use [disc tests](DISC-TESTS.md) and [filtered results](dec12-results.json).
The real Wii Lite launcher and RSBE01.GCT now boot in stock Dolphin and
complete matches with the controlled desktop test client. Both boot keys
are measured from the local files. All 120 unresolved access warnings also
occurred before plugin loading with exactly the same counts on the untouched
launcher. The strict matrix is still red. Watch the separate disc evidence
and keep addressing the launch path. The first Direct/Friends test with
both GUI logins isolated in subprocesses matched 5406 fighter checks and
2707 inputs with 2402 early submissions consumed. It survived 471 relay
drops including three sync replies. That is test 12. Test 13 also passed
the separate account-through-results check for Unranked with a rematch,
5916 fighter checks, 2962 inputs and 2591 early inputs taken. Waits after
startup reached 46 ms in Direct and 44 ms in Unranked.

Hardware has no production credential handoff. The test PC creates
disposable identities, stages the Wii seat on a temporary card, drives
menu choices and submits its result after both emulators exit. Keep these
test artifacts out of downloads. Next implement device authorization and
a menu-driven, reusable session with a secure companion report channel.
Test game-to-game reconnect with the unmodified desktop. Track the
independent desktop menu fix for upstream review. The default gameplay
path uses confirmed inputs. Live corrections remain experimental.

[Wii setup 7](companion/BACKUPS.md) and [separate Wii U preview](companion/VWII.md)
are private setup releases only. Signed Wii Check 2 gets local timing
reports and checker updates. Neither preview installs a gameplay module.
Both EXEs passed smoke tests. The two-drive backup test used independent
Lite and Full PC folders, restored all 3917 entries in each and checked file
hashes. The vWii profile verified both official archives with zero missing
files. No physical SD, USB, adapter, WiiFlow, GX or vWii boot claim.

### December 12 at 13:51 Phoenix

[Wii Check 2](console/README.md) is a standalone hardware benchmark. The
game module remains in isolated staging. Keep confirmed inputs as default.
Fast polling belongs in a separate opt-in test. No rankings or real accounts.

[Mixed runs](dec12-results.json) used a controlled desktop test opponent.
With WII_PREDICT_TEST the first Unranked window resolved 64 predictions,
including 8 late corrections and 3442 matching fighter checks. Direct 03
faulted in the effects path, 04 passed, and 05 passed with expanded effect
coverage. Longer Direct 06 and Unranked 07 stalled at corrections around
ticks 267 and 849. Do not ship replay. Continue the confirmed path first.
The game still depends on staging credentials, loopback endpoints, scripted
selection and the desktop test peer. Physical matchmaking remains open.

The bounded input decoder passed 256 GekkoLib comparison sessions over
61440 frames including 2758 drops and 4173 duplicates. This checks one
packet path. It cannot certify absence of remote execution risks.

### December 12 at 12:48 Phoenix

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


With the latest code Fox/Samus on Battlefield restored seven committed
frames, using 680,658 bytes. Capture peaked at 9.76 ms and restore took
10.20 ms. Mario/Marth on Final Destination used six committed entries
and one pending input. Storage reached 744,929 bytes, capture 17.02 ms
and restore 23.74 ms. Both tests compared 14 images against the full
tracked regions, corrected an actual held input and agreed through eight
additional game ticks. The second case already exceeds 16.67 ms without
rendering, networking or catch-up simulation. These are isolated emulated
tests with host assistance, not live networking or physical Wii timings.

Next, address high-change bursts and capture cost. Compare the recorder
against both offline branches again before any connected rewind.

### December 12 at 12:21 Phoenix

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

See [MIXED-CAPTURE.md](MIXED-CAPTURE.md) for reproduction and limits.
Next, test sustained ring wrap and validate the four-group resource schedule
against the offline oracle before enabling any correction in a match.

### December 12 at 12:08 Phoenix

The held Marth failure from 8f0800f is fixed in the offline harness.
See COMPACT-REPLAY.md and input-replay-results.json. Comparing the
two diagnostic failures identified independent issues. Restoring
sora_melee BSS fixed action, motion and RNG. Frame-indexed slots
fixed game pad mismatches. Both together passed on PowerPC. The new
--held option checks that the wrong A press actually persisted.

Both ports on Final Destination passed seven held ticks with --pending
and --small-journal. The engine probe has six committed deltas plus
a new uncommitted tick at correction. Storage peaked at 750,281 bytes
in these two runs. Restoring took 21.38 to 21.67 emulated ms excluding
gameplay. Seven committed deltas on that stage remain unverified and
the larger journal previously overflowed. Battlefield passed seven
committed ticks with held attack on port one. The solo emulator hook
does not implement Wii game-loop replay. The staging plugin still waits
for confirmed inputs. Next integrate the verified memory layout and
input selection into an offline in-game test, measure real simulation
costs, and retain an explicit failure path when rollback is unsafe.

### December 12 at 11:51 Phoenix

See COMPACT-REPLAY.md and converted-pad-results.json. The converted
game pad check now sees the stale A press on Marth one tick before the
action and RNG differ. Reproduce with the second-port four-tick command.
A six-tick branch with two release ticks passes on both ports under
736 KiB using --small-journal. The seven-tick Battlefield attack passed
again with both pad checks. These are offline controls. Never silently
insert releases or treat the six-tick case as fixing the held-input case.

Next trace the input conversion at gfPadSystem::updateGamePads and
ipSwitch before fighter consumption. Paused post-frame restoration of
the game pads is too late. Additional private tests restored the queue,
WiiPad, P+ per-port records and pad scratch, replay buffers and global
heaps without fixing the issue. Keep experiments isolated. No change
to the network plugin or Windows preview in this commit.

### December 12 at 11:30 Phoenix

Windows setup preview 6 adds automatic Direct and Unranked history
on sign-in and game totals for the displayed matches. See
companion/preview6-results.json. The EXE passed a startup smoke test.
The companion source UI passed signup, activation, login, account
isolation, friends and per-account win and loss checks against private
staging. The initial Friends test process crashed in Tcl cleanup
and lost its relay. A staging restart failed while ports were occupied.
After cleanup the Friends UI ran in a separate process. The next
two Direct and two Unranked games passed with the patched desktop
peer, 13,350 fighter comparisons and 6,683 inputs. Midpoint hints
reduced wrong predictions from 536 to 297 in these four games.
Wii still waits for confirmed controls. Peak waits reached 50 ms
after startup. The companion installs only the offline Project+ base.
No retail console credentials or automatic updates are included.

### December 12 at 11:17 Phoenix

COMPACT-REPLAY.md and compact-replay-results.json now cover direct
access to 53 disjoint regions inside the standalone PowerPC probe.
The 24 repeated cases passed with 300 ticks checked and 84 divergent.
The four depth-seven trials include 24,836 bytes of layout overhead
each. The maximum total was 744,729 of 753,664 bytes. Capture took
7.786 to 8.227 emulated ms and restore took 9.808 to 10.138 ms.
Guard bytes and all sampled data matched. The new regression tests
exercise 256 layouts and every single-bit change on a blank 1 KiB page.

The probe uses relocated private data and a second Dolphin process.
The network plugin still waits for confirmed input. Next test a wider
set of actions and stages, measure coverage and overflow, and tackle
in-game execution and replay costs before enabling speculation.
Do not transfer this probe or the staging plugin to a player card.

### December 12 at 11:03 Phoenix

See COMPACT-REPLAY.md and compact-replay-results.json. Both final
offline sweeps passed. All 24 corrections, 84 deliberately divergent
ticks and 300 checked replay ticks are from one Fox and Samus fixture.
These repeat the prior cases with a bounded journal. The four depth-seven
corrections used the output of a standalone PowerPC probe on actual
match data. Peak PowerPC journal use was 721,320 of 753,664 bytes.
The host journal peaked at 721,340. The independent harness still
holds full reference images on the desktop for exact verification.

The full scan was much too slow. A synthetic PowerPC run took about
379 ms per capture before narrowing the selection and reusing parity.
The final sweeps scan 1,315,840 of 14,603,264 bytes with an independent
check of all omitted ranges at each speculative tick. The measured
PowerPC costs were 13.61 to 14.08 ms per capture and 22.70 to 23.12 ms
per seven-frame restore. These emulated timings exclude gameplay and
transport. The margin around warmup changes is empirical. Keep the
full reference check in the offline experiment. Do not trust these
ranges for arbitrary moves or enable this path for network players.

Next reduce scanning and compression costs, support noncontiguous
in-game memory, establish coverage for unseen changes and guard
against overflow before integrating with the native simulation loop.
Console login, updates and diagnostics remain open. Jev ratings on
the latest evidence out of 100 were 53 mixed, 59 staging login,
3 hardware, 33 Wii rollback and 3 release. These reflect the supplied
evidence and vary by prompt. They are not measurements of reliability.

### December 12 at 10:42 Phoenix

Host-assisted offline correction now works for 24 controlled branches of
Fox versus Samus on Battlefield. The two final sweeps in
offline-replay-results.json cover both ports, walking in the wrong
direction and substituting attack for jump, at depths two through seven.
The initial field of input latency makes a single wrong tick insufficient
to demonstrate a fighter divergence in this fixture. No depth-one claim.
Each case starts with two matching clean controls, then requires the
wrong branch to actually change the selected fighter. Across these cases
84 wrong ticks differed. All 300 replayed ticks (depth plus eight per
case) matched both fighters' sampled fields, RNG and game counters.

From game-code/PPOnline using the snapshot_pressure.py environment run
`py -3.12 tests/snapshot_pressure.py --offline-replay 7 --sweep first.json`
and repeat with --second-port and a new output. Use only a fresh offline
instance. A temporary private emulator state establishes identical starts.
Within each correction the host runs the same WordUndo code as staging,
compares the reversed image with the initial capture, writes changed
pages to the paused guest, verifies every selected byte and replays
correct inputs through normal emulation. It never reloads a Dolphin
state to correct a wrong branch. No memory contents go into the report.

Earlier diagnostic branches froze after restoring the two fighter
instance heaps. The clock and controller-only controls kept running.
Including fighter resources stopped the freeze, but attack correction
entered status 124 for one tick. Restoring System too fixed that case.
Effect heap experiments could stall. This selection is incomplete for
general play. It does not establish sound, effects, rendering, alternate
characters, asynchronous loads, network replay or real-time behavior.

Each host mirror used 14,603,200 bytes plus transient oracle copies.
The largest undo log used 612,056 bytes. The union of changed 64-byte
blocks peaked at 102,080 bytes. These blocks are known retrospectively.
Their combined 714,136 bytes exclude indexes and capture overhead.
Never treat an observed set of writes as sufficient for an unseen move.
Next work is bounded capture before writes and replay on the native game
loop without re-presenting output. The staging network client continues
to wait on confirmed inputs. Console sign-in and deployment remain open.

### December 12 at 10:21 Phoenix

Full-round timing evidence is in round-timing-results.json. Reproduce
with the desktop-wifi.patch build and the Friends command in
DESKTOP-WIFI.md plus --wii-delay=-1 (Aggressive) or --wii-delay=-2
(Smooth). Each setting ran one Direct connection with a rematch. Both
pairs passed with zero warnings. The same relay policy dropped 551 and
627 packets respectively. Neither service nor emulator represents Wi-Fi
or Ethernet performance on a physical console.

At Game Set the Wii now records startup and post-start waits, hints,
early inputs and prediction errors. Compare the same confirmed ticks
against a last-input baseline. Across 6,535 ticks, early Classic input
was consumed 5,657 times. Midpoint suggestions fixed 255 guesses and
spoiled one, reducing mismatches from 516 to 262. This measures controller
prediction only. Aggressive had 177 waits of at least 34 ms in 2,901 ticks.
Smooth had 90 in 3,634 ticks. Peaks were 60 and 61 ms. Different ping,
input lead and game lengths prevent a causal comparison. Keep the
default unchanged. Do not infer stall-free gameplay or live rollback.

The first matrix process started before the final timing validator was
added. Both raw result sets passed when rechecked with the current code.
The reader verifies the final counters, continuous tick sequence and
desktop controller coverage. Older traces without round totals remain
readable. Use an explicit --wii-delay with --full-set or --rematch to
require totals on a new run. No active game tests remain.

### December 12 at 10:15 Phoenix

Strict mixed tests passed for four complete games with the local
desktop-wifi.patch candidate. The installed launcher was unchanged.
See DESKTOP-WIFI.md and desktop-wifi-results.json. Test the unmodified
release separately. The same-revision unmodified control reproduced all
six desktop warnings. The fix can be applied separately for review by
Sarahkittyy. Do not include the Wii test harness in that submission.

Run 100 used the Wii-host Unranked stage 45 flags from run 99 without
--save-countdown and with --desktop-test-rel. The desktop-host Direct
pair used stage 5, Friends, jitter and --lose-sync. Both used Classic and
--heap-audit. The four games matched 13,766 fighter checks and 6,891
inputs. Independent sign-ins, game logout, stats and companion histories
passed on isolated local services. The two-player Direct pair dropped
609 packets and withheld three synchronization replies. The two sampled
post-start peaks through tick 1200 were 54 and 43 ms on Direct and
23 and 23 ms on Unranked. Investigate stalls before claiming low latency.
No ranked games or uncontrolled opponents.

Jev scores for this evidence were 85 mixed play, 88 staging accounts,
3 hardware, 53 Wii rollback and 6 release out of 100. The rollback
score overstates what the code does. Only the desktop replayed live
fighters. Wii waits on confirmed pads and restores private copies.
Do not treat the ratings as pass rates. Continue with full state capture
and resimulation, further stage and input mode coverage, device pairing,
updates and diagnostics. No retail release or upstream submission.

### December 12 at 10:04 Phoenix

Run 99 used the flags of run 96 plus --heap-audit. Stock Dolphin ran the
Wii PowerPC client against Sarahkittyy's installed desktop client using
disposable accounts and loopback services. Unranked and rematch finished.
6,838 fighter checks and 3,423 inputs matched, including both winner and
stage reports. Companion history, Wii badges, retry deduplication and
independent sign-out passed. Post-start waits peaked at 22 and 20 ms
through tick 1200 respectively. Desktop memory warnings failed both
short samples and the full pair. See region-audit-results.json.

The staging-only mirror covers both fighter heaps plus 46 static spans
from gp-v29 (15,264 extra bytes before padding). Two initial probes stopped
at tick 240 on a low OS address. Excluding that range kept the existing
address boundary. The corrected stage 45 and 33 probes and run 99 completed
14 windows with seven hash-checked restores each. Peak word journal use
was 36,456 of 73,728 bytes in addition to the 687,936 byte mirror.
The mirror, packing and seven validation hashes add work. Do not infer
hardware performance or full-state determinism. Only PC rolls back live.

From game-code/PPOnline with the same isolated harness environment, run
py -3.12 tests/snapshot_pressure.py --regions --chunk 64 --samples 12
--countdown <private-countdown.sav> <new-output.json> on one line. Omit
--countdown for offline Versus. A disposable Netplay boot timed out at
CSS, so the desktop-plugin measurements use private countdowns. The
rematch repeated frame 65. Three attempts rejected it before the probe
was updated to wait at most eight fields for the next tick. Count only
consecutive game frames. Run 99 then passed frames 61-73 and 65-77. The host
oracle checks all selected bytes after every capture and each of seven
reversals. A 60 MB mirror plus oracle copies is PC-only. Console rollback
still needs complete coverage, bounded state capture and replay without
duplicating presentation or network side effects. Pairing, automatic
updates, diagnostics and physical crossplay remain open. Keep this
diagnostic build off user cards.

Jev evidence ratings out of 100 for this batch were 83 mixed gameplay,
86 concurrent staging sessions and history, 4 hardware, 18 live Wii
rollback and 9 release. These scores are qualitative, not pass rates.

### December 12 at 09:48 Phoenix

Latest code 733b170. Run 98 used --desktop --desktop-menu --new-accounts
--pc-host --stream --both-pads --full-set --rematch --stage-5
--check-companion --classic --jitter --save-countdown --approach
--lose-sync --friends. The friend request, acceptance and both Direct codes
passed. After three withheld synchronization replies and 603 relay drops,
two games completed with 6,820 matching fighter checks and 3,414 inputs.
Both histories and the concurrent PC sign-in checks passed. The first
game peaked at 48 ms after startup through tick 1200. The second game
peaked at 53 ms through tick 1800 with 59 waits at least 34 ms. Two more
512-case checksum runs passed. Both games still failed desktop warnings.

Across runs 96-98 the six games matched 20,644 fighter checks and 10,334
inputs, with 3,072 controller recovery simulations. These totals exclude
short samples. The native client still waits instead of resimulating the
game. Keep the current build off real SD cards. The next engineering work
is live state coverage outside the two fighter heaps, deterministic replay,
desktop CSS diagnostics and console provisioning. The offline Project+
installer, Windows account flow, launcher integration patch and badge
patch can be reviewed separately. No public deployment was performed.

### December 12 at 09:45 Phoenix

733b170, Wii host with --desktop --desktop-menu --new-accounts --wii-host
--unranked --stream --both-pads --full-set --rematch --check-companion
--classic --save-countdown --approach. Run 96 used --stage-45 and run
97 used --stage-33. No injected loss. Both pairs finished and returned
for the rematch. All 13,824 fighter checks and 6,920 input comparisons
agreed, including RNG. Both desktop result submissions matched in each
run. History, badges, deduplication and independent logout passed. The
peak wait after the first input in the sampled intervals was 19 ms, with
89 to 218 ms at startup. At the last reported interval the cumulative
early ACK counts were 167, 8, 774 and 37 respectively. replay_captures.py
passed 512 checksum schedules per game. All strict runs failed for
desktop memory warnings. See input-timing-results.json.

### December 12 at 09:41 Phoenix

Sweep 4 in heap-matrix-results.json used the smaller build before the ACK
change. Eight of ten samples reached their intended stop and matched. 45
hit the ACK stall and 33 timed out. Sweep 5 used the updated build with
--classic --heap-audit --stages 45 33 45 33. Without simulated loss,
94 and 140 early cumulative ACKs were processed through tick 600.
The last two used jitter with 250 dropped datagrams in total. None of the
four samples filled the resend queue or timed out. All 5,310 fighter checks,
2,985 inputs, RNG and 56 private heap restores matched. Peak waits after
the first input through tick 600 were 17, 19, 42 and 48 ms. Startup waits
215, 214, 245 and 236 ms. All four failed desktop memory warnings. No
claim that the earlier Smashville timeout had the same cause.

### December 12 at 09:35 Phoenix

The smaller pre-ACK-fix build reproduced a stage 45 stall. At frame 484
the native peer had received 496 inputs but the desktop had only
acknowledged 420 of 484 normal submissions. The 64-slot resend queue was
full and four seconds of pumping did not help. A separate stage 33 trial
timed out waiting for input 356. The stage numbers identify the fixtures,
not a proven cause.

The pad thread can queue an early packet one or two frames ahead of the
game thread. The desktop's cumulative ACK then arrived above submitted
and the Wii rejected even its confirmed prefix. The fix accepts that
prefix only within the early queue bound. It never frees an unsubmitted
frame. Early evidence resets on each handshake. See GEKKO.md.
100,000 synthetic early ACK cases passed. A 256-session transport matrix
passed 61,440 frames. A separate adapter test subsequently forced early
delivery against the real GekkoLib peer and verified all 240 such ACKs.
The staging request was 513,372 bytes, non-staging 433,132 bytes.

Account distinction: the Windows companion and the separate staging game
session can co-exist. The upstream matchmaker's on_hello_user replaces an
older online game connection. Simultaneous games are not established.
Stats here used the staging reporter and local database. Production Wii
pairing, rollout, diagnostics and console gameplay remain open.

### December 12 at 09:27 Phoenix

heap-matrix-results.json stores separate short Unranked sweeps. Fresh
local accounts, native host, same fixed match seed, varied stages,
GameCube and Classic inputs with and without relay jitter. These are
bounded samples. Match history requires separate full-set runs.

1. The first 15-stage run used 33e21c8 game code with the harness
   evolving during the sweep. The first five used desktop-first shutdown.
   Stages 5, 3, 6 and 1 timed out on disconnect after the sample target.
   Stage 33 stopped at 385 before the target. Stage 2 hit a shared stop
   marker during test cleanup. Stage 4 differed at the final sampled P1
   frame 783 before the refresh fix. Stage 12 lost its refreshed trace
   during cleanup. Current cleanup uses a separate profile variable.
   Stage 13 hit the fixed journal cap and stage 45 failed to submit.
   None passed the strict gate. Prior sample agreement alone is insufficient.
2. The 519,644-byte build faulted before play on 12, 13, 4 and 33. Stopped
   at the build-change guard before launching more. Retain those results.
   The warning threshold now reflects the smallest observed failing build.
3. The smaller build reuses idle ticket storage for TaskOrder after peer
   setup, before heap audits, saving 6,408 bytes. It requests 513,236.
   There is no safe-size guarantee. The shared pool is still limited to
   1,344 entries, with no increase in the diagnostic allocation.
   Stages 12 and 13 matched both traces and completed 28 private restores.
   Both still failed desktop memory warnings. Neither repeated a single
   frame above 192 changed blocks. Peak measured occupancy 746 of 1,344.

If an ACK has not freed a resend slot the native fixture now pumps the
connection up to the existing deadline without overwriting old packets.
Stage 45's original cause was not proven. The standalone Link checks
passed 4,096 full-window cases. test_wii_gekko.py --matrix passed 256
sessions with 61,440 controller frames, 2,758 drops, 4,173 duplicates and
384 missing handshake replies. This is protocol coverage only.

### December 12 at 09:21 Phoenix

Replayed 512 input recovery scenarios for each of runs 91 through 95,
both games, using replay_captures.py. All 5,120 passed at depths up to
seven. They check controller recovery with a checksum fixture. These
are not additional matches.

A short sample used to stop the desktop session before the Wii process
stopped. Several samples got a native disconnect after reaching the target
of 720. The harness now stops the native sample first, using its own stop
file. It waits for process exit before flushing the desktop controller log.
The bounded stream deadline is now 45 seconds. Full sets still use 105.
To avoid reading a predicted tail, refresh_sample gets the entire original
frame interval again after at least seven further frames. Missing frames
and short traces fail. Both traces stay in private test storage.

The full fighter heap diagnostic hit its old 192-block limit on stage 13
tick 542. The new staging build lends the seven frames a shared pool of
1,344 entries with the same 764,448-byte allocation. A short burst can
use several frames' spare space. The test aborts if the pool fills. For
each sampled window the metrics record the high single-frame usage and
total occupancy. Host tests covered 100,000 burst, wrap and rewind cases
and a separate overflow test. The intermediate build requested 519,196 bytes before ACK diagnostics.

### December 12 at 09:13 Phoenix

Windows setup preview 5 adds Find SD card, Windows drive and filesystem
checks, volume changes and write flushing. Verified both 3.2.1 archives
in separate disposable staging folders. Each installed 3,713 base files,
then three additional Hackless files, with zero missing on both rechecks.
Nine card and Friends tests passed, including simulated media swaps.
The packaged UI smoke test exercised a staging folder, rejected desktop
Netplay media and opened the Account window. No physical card was attached.
SHA-256 cec6f3d5790e585d82b793411bec65d2507ed8614ca2709241202f2add6a1875.
This preview does not install online play, pair a Wii or auto-update.

### December 12 at 09:08 Phoenix

Run 95 used 33e21c8, run 88 plus --heap-audit. The GameCube Smooth
pair on Smashville matched 6,882 fighter checks, 3,445 inputs, RNG and
history. Desktop memory warnings failed the strict check. Eleven windows
verified 77 private restores. Max 172 of 192 blocks. Emulated peak capture
3.16 ms and all seven restores together up to 1.01 ms. With checksum
verification the diagnostic peaked at 48.51 ms. No physical Wii timing.
Through tick 1200 post-start waits peaked at 46 and 43 ms in these games.
At least 17 ms in 133 and 50 ticks respectively. Do not promise no lag.

In input-timing-results.json capacity rows give tick, largest contiguous
Network block, fighter 1 size and fighter 2 size in bytes. fullHeapAudit
rows give tick, combined size, max blocks, peak ticks and restore count.
heapCosts gives tick, peak capture and sum of restores in 60.75 MHz ticks.
postStart gives tick, initial wait ms, later peak ms, counts at 17 and 34 ms.
These are measurements from staging. Do not distribute the staging REL.

### December 12 at 09:06 Phoenix

The earlier 239 ms wait occurred at tick zero on the Wii-hosted rematch.
The latest build separates the first wait from later stalls in postStart.
Run 93 used run 91 plus --friends. The direct friend-code pair changed
worlds from 0 to 1 with all 5,882 fighter checks and 2,945 inputs matching.
All 24 samples reported 804,544 contiguous free bytes after stage load.
The staging-only --heap-audit flag uses a 764,448-byte temporary allocation
from the existing Network heap. It includes two full 335,872 byte fighter
heap copies, 192 undo entries per frame for seven frames, plus the bitmap.
Each window starts at tick 240 + 300n. Undo runs against private memory.
Run 94 used run 91 plus --heap-audit. All 91 reverse steps matched the
stored XXH3 digests in 13 windows, peak 167 blocks. The diagnostic peaked
at 49.46 ms emulated time including seven checksums. 8,216 fighter checks,
4,112 inputs, RNG and history matched. Both 93 and 94 failed desktop
warnings. This excludes other mutable game state, simulation replay and
any proof of real Wii performance. Do not enable it as a gameplay option.

### December 12 at 09:00 Phoenix

Run 92 used 633851a, --wii-host --unranked --stage-5 in place of
--pc-host --stage-33, omitting --lose-sync. P+ loaded world index 1
twice before construction, then world index 0 in the rematch. The file
selection gate passed. 6,414 fighter checks, 3,211 inputs, RNG, results
and account histories agreed. The desktop memory gate failed and native
waits peaked at 239 ms under loss. Do not claim low latency.

### December 12 at 08:59 Phoenix

See input-timing-results.json. The first filtered build exposed the
Mushroomy Kingdom startup failure from Sarahkittyy's issue 252. Run 89
Unranked and run 90 Direct rematch disagreed only at byte 20 of 457
setup bytes, in opposite directions. The PC host sent the right variant
both times, then P+ chose a different file on the Wii.

The new WII_STAGING hook runs at sora_melee .text +0x23f208 before the
P+ file branch, using Sarahkittyy's seed and match index rule. Preserve
fixed, dual-load and keep settings. Construction respects already loaded
worlds. test_wii_inputs.py checks 65,536 flag and operation combinations,
255 ranges and mismatch handling. validate_substage checks the file log
against construction and the rematch index. No relaxation to the setup key.
Staging request 515,940 bytes. Run 91 used the flags for run 83 with
--stage-5. Both rounds loaded world index 1. All 6,154 fighter checks,
3,081 inputs, RNG and history matched. Desktop warnings failed the run.
Only desktop resimulated. The Wii waited for confirmed inputs.

### December 12 at 08:50 Phoenix

The staging game now chooses delay at each start from Sarahkittyy's
GameplaySession.h profiles. Use --wii-delay=-1 for Aggressive, -2 Smooth,
-3 zero, 0 Normal (default), or 1..9 fixed with a mixed pair. This is
a harness setting only. Like desktop, each player chooses independently.
The native Classic Controller uses its pad pass one frame early. A zero
setting stays at zero. GameCube takes the full profile delay. Early
bookings, fallback submits and midpoint hints all use the selected lead.
No live delay changes or on-console UI are implemented.

Run 87 repeated run 83 with Normal. 71 and 78 ms measured control RTT
selected 1 and 2 frames, so the early Classic input leads were 0 and 1.
All 6,764 fighter checks and 3,386 inputs matched. Run 88 removed
--classic and added --wii-delay=-2. The GameCube pad used the full
three frames in both games. All 6,716 fighter checks and 3,362 inputs
matched. Both runs passed history and logout and failed desktop warnings.
These runs used exponential smoothing before the burst filter was added.
The first attempt at run 86 stopped at link time in the Windows no-CRT
DLL. The test wrapper now supplies the required floating point marker.

The newer filter uses the previous sample, excluding both neighbors of a
gap under 50 ms and discarding RTT over 5 seconds. test_wii_inputs.py
compiled the upstream filter and delay profile functions as the reference.
100,000 ping samples and 130,013 setting cases passed, including clock
wrap, two fields, timing boundaries and all fixed levels. The filtered
staging REL requested 515,332 bytes, non-staging 433,156. The filter
does not implement native fighter rollback or remove the need to wait.

### December 12 at 08:42 Phoenix

Code aad5457. The latest six games used the same staging REL in stock
Dolphin vs Sarahkittyy's installed desktop client on private loopback
services with fresh disposable accounts. 83 Direct, 84 friend request
and copied codes into Direct, 85 Unranked stages 4 then 1. See
desktop-host-results.json. Across all six games, 18,314 fighter checks,
9,169 controller records and RNG agreed through the deciding inputs.
The relay dropped 1,542 datagrams. Both histories, Wii badge, result
deduplication and PC survival after game logout passed. The independent
desktop replay of 83 game two matched all 1,611 frames with 27 rollbacks.
512 checksum scenarios per capture also passed. These 3,072 checks
exercise input recovery only. They do not resimulate Brawl fighters.

The overall test still fails for every pair due to desktop memory
warnings. See also the two-PC controls and upstream docs/game-code.md.
Peak recorded Wii input wait in the interval logs reached 64 ms. Only
desktop rolled back fighters. Do not enable an online SD install.
The production work below remains open, including native rollback, the
console account flow, actual lobby and controller UI, authenticated
updates and diagnostics. Preview 4 is the offline base installer.
No physical Wii, wireless link, tether, public account or Ranked testing.

### December 12 at 08:38 Phoenix

The repeated move discrepancy reproduced in run 82 has a staging fix.
In both games the lookup at 8002dc40 for P1 returned a different object
(type word 47008300) while P2 resolved to its own fighter. P1 object IDs
were 10056 and 10057 hex. Only the Wii guest initialized the object
counter so early that the desktop frame-one serial could reuse an ID
already assigned to an object. The guest now uses separate pre-barrier
IDs, starting at (2 + match index) << 16, then switches to the desktop
counter for fighter simulation. The Wii host keeps its original counter.
No changes to damage math, match rules or move history writes.

Run 83 used --pc-host --desktop --desktop-menu --new-accounts --stream
--both-pads --full-set --rematch --stage-33 --check-companion --classic
--jitter --save-countdown --approach --lose-sync --stock. Guest counters
20059 and 30057 switched to host values 10057 and 10055 respectively.
Each fighter resolved to itself in both games. P1 repeated hit increments
of 12, 10.92 and 9.96 matched in game two. All 6,074 fighter observations,
3,041 controller records and RNG matched. Histories and logout passed.
The new check_lookups rejects both old captures from run 82 and accepts
both from run 83. The desktop memory warning check still fails. These
are controlled emulator observations, not retail or rollback verification.
The staging REL requests 513,692 bytes. Never copy it to a physical card.

### December 12 at 08:33 Phoenix

Run 80 after the timer change used --approach --lose-sync. Three of 13
handshake replies were withheld. Both games started, both diverged.
In game one desktop ended at F1842 vs Wii F1843. First damage difference
F964. The comparison now includes observations through the earlier end
when the two deciding frames differ and still rejects the report.
In game two P2 damage diverged at F572. The native simulation aborted
at F2137. All 3,740 controller comparisons across both games matched.

Run 81 reversed roles using --wii-host --stage-33 --variant-6 --classic
--jitter --approach with --save-countdown. See wii-host-damage-results.json.
P2, now the desktop attacker, advanced the Wii repeated move queue for
three consecutive hits. Both games matched 6,382 fighter checks and 3,195
input records despite 506 dropped datagrams. The two histories and PC
logout isolation passed. The strict desktop memory warning gate failed.
Wii P2 also updated its queue on a hit in run 80 when desktop hosted.
This narrows the failure to P1 in the observations so far. Do not treat
hosting the match on Wii as a fix.

### December 12 at 08:26 Phoenix

Run 79 logged record=1 at F120 on both players. The first game matched
2,782 fighter checks. Game two became Silent 5.115 seconds after entering
the new lobby, before a second handshake. Lobby::nextGame kept the last
heard timestamp from the previous game and spent some of its 7.2 second
limit on the Game Set banner. The next game now starts its own timer.
test_wii_ticket.py checked the final millisecond and expiry, including
wrap and a rejected second reset. This timer change does not establish
why a peer stopped being heard. Keep the rematch failure visible.

### December 12 at 08:24 Phoenix

Run 78 used --approach --lose-sync with the same private Direct flags
and --save-countdown. Approach adds a dash and turn when desktop P1
starts on the left. P2 took 4 damage at F664. A second grounded attack
at F1034 disagreed for 175 checks, while all 1,365 controller frames
and RNG matched. Game two matched 2,568 fighter observations. Desktop
replay of game one matched all 1,363 frames including five rollbacks.
The --trace-moves sampling saw P1 history change from 0000 to 4002
(move id 1, serial 9) then 3804 (move id 1, serial 19). Wii recorded no
such index changes. Both builds need to record attacks identically.

Read-only diagnosis for the isolated 3.2.1 build. ftOwner data +0xcc8
is passed to 808e006c at 808e0ff4. At 8081d9c8 the owner+0xa recording
flag gates the call to 808dff80. The vtable slot at +0x54 is used by
808e18f4 and 808e19d8. Compare the pending move data at data+0xc44 and
the damage event path at 8081a274 before making any gameplay change.
Do not replace stale damage with a hardcoded multiplier.

### December 12 at 08:17 Phoenix

Run 76 requested --friends --lose-sync --save-countdown with PC-hosted
Direct stage 33 Classic jitter. Both handshakes started but a native
gameplay abort prevented final relay totals. Run 77 independently verified
the loss case. The relay withheld replies 4-6 of 13. Both Game Sets,
5,508 fighter checks, 2,758 controller records and histories matched.
Desktop memory warnings failed the overall check. P1 started on the left
both times, so the repeated aerial was not exercised.

Run 76 game one matched 2,884 checks. Game two reproduced the problem with
the default toggle, flag 0x38 and first penalty 0.09 sampled throughout.
P2 received 12 at F833 and 4 at F869. At F908 another aerial added 12 on
Wii, 11.04 on desktop (8 percent reduction). All 1,794 compared pad records
matched, but 1,597 fighter checks differed. PC reached Game Set. Native
aborted at F1916 when the desktop stopped sending inputs. Replaying the
private desktop countdown with --disable-staling matched all 3,592 Wii
checks and RNG through the abort. Normal replay matched the original PC
over 1,774 frames with four rollbacks. Keep both failures visible.

The latest tests preserve partial evidence even on timeout and check
failed starts, warning addresses, task mismatches and absence of valid
starts separately from the test process exit code. Use test_mixed_gate.py.
Add --trace-moves to replay_desktop.py to sample the attack history during
offline playback. Do not infer parity from sparse sampling.

### December 12 at 08:09 Phoenix

Run 73 (two games, --repeat-attack) stalled on the second start. Wii
received four sync replies and saw the desktop at start without its go
signal. GekkoLib only answers a SyncRequest before its first response.
The Wii now retries SyncResponse every 200 ms once syncing, including
after local readiness until peer gameplay or an acknowledgment arrives.
It stops simulation and rejects results on a failed start. The staging
runner closes the isolated pair. This is not a production reconnect UI.

Run 75 isolated the failure path. Use --block-sync with --pc-host
--desktop --desktop-menu --new-accounts --stream --both-pads --full-set
--stage-33 --check-companion --classic --jitter --stock. The relay blocked
all 53 Wii sync replies. Wii aborted without entering gameplay, PostgreSQL
had zero game reports and PC remained signed in after game logout. Two
desktop menu warnings still occurred. Use --lose-sync instead to suppress
replies 4 through 6 only.

Run 74 using the same flags completed two Game Sets, rematch, stats and
independent logout. 6,388 fighter checks and 3,198 input records matched.
The staling samples showed the default flag and 0.09 first penalty.
Desktop memory warnings remain fatal. This run cannot clear runs 70-71.
See desktop-host-results.json for individual failures and observations.

From PPOnline, py -3.12 tests/test_wii_gekko.py --matrix passed 256
sessions with the vendored PC library. 61,440 input frames, 384 suppressed
handshake replies, 2,758 dropped input packets and 4,173 duplicates.
These are protocol sessions, not 256 matches. Both RELs linked. The
staging build requested 512,668 bytes, non-staging 432,580. Neither
build is ready to install for real online play.

### December 12 at 08:03 Phoenix

Run 71 game 1 now has a reproducible diagnostic. From PPOnline use
`py -3.12 tests/replay_desktop.py EVIDENCE/game1 --disable-staling`.
This experiment intentionally returns a failure status. It changes only
the in-memory Code Menu in the offline desktop replay. It cannot certify a
match. With repeated-move damage reduction disabled, seven desktop rollbacks
reproduced all four fighter differences beginning at F830 and the RNG change
at desktop F832. Comparing this replay against the original Wii observations
instead gave 3,430 matching fighter checks with no missing frames or RNG
differences. Run 70 independently showed 12, 4, 12 damage increments on
Wii versus 10.92, 4, 10.20 on desktop after the earlier 12 damage attack.
This isolates a rule or move history discrepancy but does not explain its origin.

Run 72 wrote disconnected pads to the two unused ports as desktop does.
A temporary check tried setting ftManager+0x6e bit 3 in default mode
at F120. It was already set in both games (0x38). The write was removed.
Both rounds started P1 on the left and did not cover the attack sequence.
6,736 fighter checks matched. Desktop memory warnings still failed the gate.
The current build only reads the toggle, flags and first penalty every
120 ticks. Project+ 3.2.1 NETPLAY Staling Toggle uses 0x804e2194 with
default 0, on 1, off 2. Check the move history and multiplier table across
stocks, including a right-side P1 spawn. Use --repeat-attack to exercise
repeated grounded attacks separately from the normal airborne script.


### December 12 at 07:53 Phoenix

Release blocker. The latest desktop-hosted results include two gameplay
disagreements. See desktop-host-results.json. Use --pc-host with the
rematch flags and --classic --jitter --check-companion. Run 69 Unranked
switched from stage 45 to 1. All 7,074 fighter observations and 3,541
controller frames matched through 596 drops, including history and
independent sign-out. Desktop warnings still failed the overall gate.

Run 70 used --friends --stage-33 in Direct. Both games loaded variant 6.
In game one all 1,902 compared controller frames agreed. The first fighter
difference was port 0 at F1273. Desktop went from action 51 to 24 one tick
before Wii. First RNG discrepancy F1274. Both reported 4-0 at F2020, but
P2 damage differed (desktop 25.12, Wii 28). The audit refused to submit
the native result. The second game matched on separate audit. The harness
now saves both games before checking either. test_outcome_conflict.py keeps
a conflicting damage value fatal even if winner and stock counts agree.

Run 71 used the same stage, roles and relay settings with --save-countdown
instead of --friends. In game one desktop port 0 resumed falling in action
51 one frame before Wii at F830, then landed one frame earlier. Four fighter
observations and one RNG observation differed. All 1,717 controller records
agreed. Game two matched. Neither run is a clean crossplay pass.

For trusted, locally generated staging captures only, run from PPOnline
with the same private environment as the mixed tests. Never upload savestates,
controller logs or game data.

    py -3.12 tests/replay_desktop.py EVIDENCE/game1
    py -3.12 tests/replay_desktop.py EVIDENCE/game1 --flat

Repeat for game2. Raw offline playback of the first log missed a rollback
to frame zero because the network handshake owned its initial save. With
--raw it diverged twice at F223 and executed six of seven corrections.
The default restores that save flag in a temporary copy for offline use.
It matched both desktop traces over 1,715 and 1,903 frames with seven and
nine corrections. Flattened playback also matched both. This does not
resolve the live Wii discrepancy. Do not swap countdown states across games
even with the same setup key. A substitute state for run 70 ended early.

### December 12 at 07:38 Phoenix

Windows companion preview 4, SHA-256
6f6ae26952dd941305690cfd10fdede9620ea7f1731a751cdc477aed91f05182,
adds Friends to preview 3. The packaged app passed --smoke. The real Tk
buttons tested against disposable local accounts cover sending, incoming
and outgoing requests, accepting, declining in a separate session and
copying codes for Direct. The clipboard is redirected into a test list.
An early test signed in too often. Two simultaneous windows now reuse
independent sessions. A decline remains private on the service. No live
users received requests. Run --friends-only and --decline-only separately
with --stock --desktop --desktop-menu --new-accounts --check-companion
--friends. Set BO_COMPANION_DIR to this branch's companion directory.

Run 68 used --friends with the run 63 Direct flags. The harness took both
opponent codes from the UI and played two games in the same session. All
6,226 fighter checks, 3,117 controller frames, RNG and 330 audit windows
matched. Both history views, badge, results, retries and independent logout
passed. The strict desktop warning gate failed. The desktop companion
supports friend requests and copying a code. It does not initiate a Wii
invite, install an online build, pair a console or transfer credentials.

### December 12 at 07:30 Phoenix

New staging-only PowerPC undo audit. Every eight ticks after tick 120,
mirror a rotating 2 KiB section from alternating fighter heaps. Compare
each transition, preserve the previous 64-byte blocks, undo all seven steps
and compare XXH3 against each saved digest. The test never restores into
live game memory or suppresses the wait for confirmed controllers.

Runs 64 and 65 requested 581,068 and 529,220 bytes for the native plugin.
Both faulted before match entry, even though the desktop build limit was
600,000. A native build warning now starts at 512 KiB. This is a diagnostic
threshold, not a known safe limit. Run 66 instead reused part of the cleared
ENet allocator after the ticket host was destroyed. It requested 512,028
bytes and entered both games. Heap pressure is a hypothesis for the two
earlier failures.

Run 66 added --classic --jitter to run 63. The Direct pair verified 300
seven-frame windows, including 41 changed blocks. Peak audit time in
emulated timebase ticks was 28,170. Across 458 drops all 5,602 fighter
checks, RNG observations and 2,805 controller frames agreed. Histories,
companion displays and independent sign-out passed. Desktop warnings remain.
This sparse mirror does not cover the whole game state or establish timing
on hardware. The Wii still waits for confirmed inputs.

Run 67 repeated run 62 with the new audit. Through 488 drops all 6,140
fighter checks, RNG observations and 3,074 controller frames matched. The
audit checked 300 windows with 45 changed blocks. Desktop memory warnings
still fail the overall test. Peak waits through tick 1,200 were 263 ms and
242 ms. Suggestions helped on 123 inputs and hurt on one. Early Classic
samples consumed by tick 1,200 were 1,081 and 1,069. The same history and
independent logout checks passed. See rematch-results.json, last two sets.

### December 12 at 07:23 Phoenix

Run 63 completed a Direct rematch on Smashville using the same flags as
run 62 minus --unranked --classic --jitter and using --stage-33. Both games,
5,452 fighter observations and 2,730 input frames agreed. The same history
and account checks passed, with the desktop warning gate still failing.
See rematch-results.json for both final sets. The native host supplied the
stage. Player-controlled stage selection still needs work.

Replayed controller captures from runs 59 through 63 (ten games) with
tests/replay_captures.py. All ten passed 512 deterministic timing scenarios
each, 5,120 checks reaching seven frames of rollback. This uses a test
checksum simulation. It does not count as 5,120 played games.

Windows preview 3 is a private prerelease with verified SHA-256
4f3a97a781eb7c8fff401138bd01e05bb36e8676d9d460f039e74cec13341c05.
The installer covers base setup and an independent desktop account session.
It does not pair a console, install a crossplay plugin or self-update.

Run 62 used the Unranked rematch flags below with --stage-6 instead of 31
and --classic --jitter --check-companion. Both games finished with 504 total
packet drops across the relay. All 6,236 fighter and 3,122 pad comparisons
agreed. No missing frames or RNG differences. Both desktop reports, the
cumulative score, both companion history displays, correct badge, duplicate
suppression and independent logout passed. Early Classic samples consumed
through tick 1,200 were 1,068 and 1,072. Suggestions helped on 49 and 56
ticks. Confirmed input waits peaked at 251 and 44 ms. Desktop memory warnings
still fail the overall test. The earlier stage 6 submit failure remains
unexplained. Run 61 had matching traces on separate audit. Its control
checker needed splitting at game boundaries to handle counter resets.

The second snapshot-pressure.json row used 64-byte blocks over 12 transitions
of an offline desktop match. Journal replayed changes to a private copy of
two 671,744-byte combined fighter heaps and undid seven frames. It restored
544 blocks and matched every earlier snapshot byte for byte. No raw data
is written. Run from game-code/PPOnline with g++ on PATH and the private
test environment, using tests/snapshot_pressure.py OUTPUT --chunk 64
--samples 12. Full heap copies and block comparisons are host test oracles.
The game needs write tracking and a safe resimulation entry point.

### December 12 at 07:16 Phoenix

The 15-stage sweep at 13cde09 is in mixed-stage-results.json. All runs
failed the strict gate. Fourteen had agreeing game samples, totaling 18,062
fighter checks and 9,916 controller comparisons. Stage 6 stopped on a native
submit failure at 505 controller checks. Stage 31 failed before play. Every
desktop recorded 800ccebc alongside the two known CSS warnings. Stage 3 is a
forced test case outside the current server stage rotation.

Stage 31 required the hazardStages exception from Sarahkittyy's
server/config/rulesets.json. It was the only differing setup byte, offset
116. Run 58 after correction matched through Game Set. The hidden launcher
then stopped at the first character select. Fixed its rematch stop condition.
Run 59 completed two Unranked games in one session with 6,152 matching fighter
checks and 3,080 matching pad frames, no missing frames or RNG differences.
The first history assertion failed because it expected only one game after
the PC had already reported both. Check the cumulative total after both
fixture reports, with a separate desktop result comparison per game.
Run with --stock --desktop --desktop-menu --new-accounts --wii-host
--unranked --stream --both-pads --full-set --rematch --stage-31.
Run 60 verified both games against independent desktop winner and stage
reports, aggregate history and badges on four sessions, deduplication and
independent sign-out. It still failed the desktop memory warning gate.
The PC pad stayed neutral in its second game when the first poll was already
running. The harness now starts its script on the first running sample and
requires both pads to vary with --both-pads. Both changed in both games of
run 59. Rematch here is a staging-only two-game driver. Real menu flow remains open.

snapshot_pressure.py uses an isolated offline desktop P+ match and publishes
counts only. The first 24 single-frame transitions at 256 bytes per block
covered a nominal 48,915,968 bytes of heap and static ranges. Peak seven-frame
changed-block volume was 1,092,352 bytes before metadata. This excludes
dynamic modules and audio, ignores writes that leave contents unchanged, and
does not bound the cost of capturing every store. Journal<Bytes> provides
preallocated, reverse-order undo storage for instrumented writes. The
synthetic rollback test passed 700,000 frames including 349,039 corrections
and 1,397,038 replay steps. No game write tracking or fighter resimulation
is active. The non-staging REL links at 432,548 bytes including allocation
overhead. It is not an installable crossplay release.

### December 12 at 06:58 Phoenix

Mirror Sarahkittyy's second seed at stMelee construction (REL 27,
.text +0x238bdc). No serial reset there. Added selectable legal stages
with --stage-33 etc. The stock test checks the stage actually played.
The host-only --variant-6 test requires --wii-host --stage-33.
Fixed fixture fields use the two bytes of existing tail padding.

Smashville runs 54 and 55, Wii hosting, matched on variants 0 and 6.
Run 56 with a desktop host in Direct at variant 6 matched with 213
scheduler nodes and passed the short test. Run 57 used --pc-host
--stage-33 --classic --jitter --stream --both-pads --full-set
--check-companion. Both ended 4-0 after 238 relay drops. All 2,958
fighter observations, RNGs and input records matched. Both UI history
views showed one Wii badge. The three additional desktop menu warnings
still failed the check. Repeat the actual Unranked desktop random pick
from 52 when possible. Keep task validation strict.

Run py -3.12 tests/mixed_matrix.py <new output folder> for a serial
sweep. Each run has fresh local accounts. Keep raw logs outside Git.
Use --desktop-host for Direct and --stages 1 33 to limit the selection.
The separate WII_NATIVE=1 WII_STAGING=0 build linked successfully at
403,360 bytes. It excludes staging gameplay and cannot be released.

### December 12 at 06:51 Phoenix

The Windows source preview now has Account. See companion/README.md.
The new packaged preview was smoke-tested locally. Preview 2 does not
include Account. Two UI tests passed against local staging accounts with
file email delivery, including failed and valid sign-in, verification,
activation and independent logout. The app keeps the session only in the
account window. No SD credentials, console pairing or live accounts tested.

In run 52 a desktop host selected stage 33 variant 6. Both hashes
matched after applying the variant, but task list 3 differed. The Wii
refused to proceed. Keep this regression. In run 53 a Wii host used
stage 1. The impaired mixed Classic game matched through Game Set
with 244 drops and 150 desktop replay frames. Both companion windows
showed the completed game with the correct Wii badge in fresh sessions.
The desktop warning check still failed as in desktop-only run 50.

### December 12 at 06:43 Phoenix

Use --classic --stream --both-pads with the desktop fixture for Wii
Classic Controller input. The setup key now incorporates the active Wii
layout as in Sarahkittyy's desktop SetupKey. The staging pad hook can
commit either of two consecutive early reads. The next iteration carries
the second read and forbids a replacement. Tests include 10,000
two-window cases. The fixture assumes nominal field timing and two
effective Gekko delay frames. Dynamic pacing and native rollback remain
open. A queue publication does not establish on-time delivery.

Run 48 finished PC-hosted Direct with a Classic Controller. The desktop
reported the same winner and stage, history and logout checks passed.
By tick 1200 the Wii had consumed 1,081 early pads. Suggestions helped
101 of 102 repeat-last errors and introduced none. The independent audit
now begins at frame 121 instead of 180, and checks the desktop's deciding
frame plus the 120-frame countdown against the native Game Set frame.
Run 49 used --jitter with --wii-host --unranked --classic. Its local
UDP relay introduced 15 to 45 ms delay, reordering and 112 drops. The
clients agreed on 724 input frames. The Wii still waited on 220 ticks
by tick 600. No WAN or physical wireless link has been tested.

Run 51 repeated the impaired Classic test through Game Set, 0-4.
The clients agreed on all 3,354 fighter samples, 1,677 RNG triples
and 1,679 pad records after 284 UDP drops. Histories, badges and
independent logout passed. Waits occurred on 771 ticks by tick 1200
with a 61 ms peak. The desktop warning gate still failed.

Control run 50 used --desktop-control --unranked --full-set --stream
--both-pads with two installed desktop clients. Both ended at 930.
Both raised all three additional return-to-menu warnings from 37, 44
and 48. Keep these visible for upstream investigation. No exemption is
made for them. The extra Direct warning 0x806bf3b8 remains unexplained.

Run py -3.12 tests/replay_captures.py <evidence directories> from PPOnline
with g++ on PATH. It verifies the corrected controller records against
native hashes, then exercises the rollback module with a checksum state
for deterministic comparisons. Runs 37, 44, 48 and 49 each passed 512
variations of arrival time, temporary loss, hint accuracy and local player
assignment, including corrections seven frames deep. These are input
replays. They do not run the game's fighters or establish Wii rollback.

### December 12 at 06:34 Phoenix

Both hosts now reach gameplay. Replace --pc-host with --wii-host to
reverse roles. The staging host takes a bounded snapshot of 71 scheduler
lists and sends names and sync counters only during the barrier. The
installed desktop uses 1193-byte pieces. The 541-byte path for newer
builds needs separate coverage for large messages. Earlier run 40
faulted during stage load. Reducing staging memory by 40 KB let the
next runs proceed, but the root cause has not been established.

Direct run 37 matched through Game Set at 4-0. The trace excludes the
post-game animation, where poses continue with a frozen frame counter.
The old instrumentation omitted the eliminated fighter for the last two
frames. Current capture includes those observations. Run 39 exposed
another incomplete pass log. The recorder now waits for the CPU to end
the session. Runs 41 and 42 exercised both controllers with Wii hosting.
Run 44 reached Game Set in Unranked with 3,002 fighter checks, 1,501 RNG
triples, 1,562 confirmed controller frames and 42 desktop resimulation
frames. No mismatches. The desktop reported the winner and stage to
local accounts independently. The harness submitted the native result
twice to verify deduplication. The correct score and one Wii badge
appeared in all four sessions. Both desktop tokens survived game logout.
This uses disposable PostgreSQL and file-only verification mail. No
login or upload UI on the Wii has been verified.

Direct repeat 45 reached Game Set, with 2,630 matching fighter checks
and 1,376 matching controller frames. RNG diverged by one draw on the
desktop at game frame 149. The independent RNG gate failed the run
and withheld the Wii history report. Investigate before relying on the
other Direct samples. Keep the desktop warnings visible. Both installed desktop clients in
the control run (43) also raised 0x800ccebc in Unranked. Reproduce with
--stock --new-accounts --desktop --desktop-menu --desktop-control --unranked.
Other desktop PCs appeared on returning to CSS, and 0x806bf3b8 in Direct.
The harness fails on those even when gameplay and stats agree.
See mixed-gameplay-results.json for per-run evidence.

### December 12 at 06:24 Phoenix

The new staging hook at 0x800171b4 submits pads once before simulation.
Compare entry RNG for F with desktop end F-1 and the subsequent fighter
sample with desktop end F. The prior hook submitted pads one frame late.
See mixed-gameplay-results.json. Direct run 35 had an idle Wii controller.
Reanalysis at the corrected observation points matched 725 controller
frames, 601 RNG triples and 1,202 fighter observations. Run 36 exercised
both controllers. All 1,208 fighter samples and 604 RNG triples matched
through 22 desktop rollbacks. That run failed the separate controller
check because the last desktop pass record was incomplete. Short runs now
request gprb_stop before quitting. Retest it and check both complete games
and short runs. These are separate observations within two games.

## PC-hosted gameplay in controlled staging

The installed Brawl Online desktop client and native plugin in stock
Dolphin now exchange real Gekko inputs. The Wii guest validates the
first-frame setup hash, 71 task lists, button holds (neutral only),
start-position permutation and frame data before acknowledging the
desktop host. It consumes confirmed inputs and tracks prediction.
The Wii still has no fighter rollback. The desktop can resimulate.

From the upstream PPOnline directory after applying the private patch,
use the isolated account and emulator prerequisites below. Add these
options to tests/test_wii_staging.py in a single process at a time.

```
--stock --desktop --desktop-menu --new-accounts --pc-host --stream --both-pads
```

Add --unranked for the second mode, --full-set for one game to Game Set,
or --pc-pad-only to keep the emulated Wii pad neutral. Without --both-pads
only the stock Dolphin controller moves. Both hosting directions use staging rules.
The game uses staging rules (4 stocks and 1 minute) and controlled inputs.
The PC's desync flag alone cannot establish parity. The Wii does not yet
exchange confirmed fighter checksums with the desktop. Check the independent
trace comparison even if the desktop reports zero desyncs.

Earlier tests reached Game Set on both PCs in Direct and Unranked.
The first mixed run with both pads showed a divergent fighter on stage
6 even though Game Set lined up. Another Direct run ended on the
desktop while the Wii fighter still had one stock. The tests also found
desktop memory warnings returning to CSS. Do not publish the staging
build or treat a shared result as proof of a deterministic game.


## Mixed emulator evidence at 05:57 Phoenix

See [selected setup runs](mixed-setup-results.json) for the diagnostic
matrix. All four role and mode combinations produced matching setup bytes
and hashes in at least one run. Only PC-hosted Direct passed the overall
setup test. Unranked on desktop host stage 13 accepted the bounded variant
and matched 93838f283ff6f971. Wii-hosted Direct matched 96bab33b62795e82.
Both failed on additional desktop memory warnings. Retest the original
stage 33 case with variant 6. Preserve the rejection of invalid memory
access even if the setup matches.

Direct with the PC hosting matched all 457 bytes, 324 from P+ Code Menu,
and the PowerPC implementation independently produced the desktop hash
9f796214604fb203. Both logins survived the test. The only desktop faults
were the documented CSS pair. Unranked with the Wii plugin hosting
also matched all bytes and hash b099e5724239cc66, but failed on desktop
invalid read 800ccebc. Some Direct runs as desktop guest logged 806bf3b8.
The tests reject either warning. No retail Wii or mixed gameplay claim.

The stage 33 desktop host selected variant 6 while the guest had 0.
The new first-match control parser accepts a bounded host variant only
with a matching init block. 8192 single-byte cases passed on the host.
A further 4096 generated P+ layouts matched upstream, and 10000
MatchSeeds vectors passed. These are component cases, not matches.
See the more recent PC-hosted gameplay results above.

## Mixed desktop fixture

Use the private staging build only. With the existing stock prerequisites,
set up Sarahkittyy's upstream harness template under run/template-user
and install Brawl Online for Windows with its netplay client and SD image.
Initialize Dolphin's pinned Externals/xxhash/xxHash submodule as well as
ENet. Include both directories when staging a build outside the checkout.
The staging build generates a scalar xxHash header with the constant table
aligned to eight bytes. Check PPOnlineMain.map for .rodata alignment at
most 32 bytes. A build with 64-byte alignment faulted during startup.
Run from game-code/PPOnline in the patched upstream checkout.

```powershell
py -3.12 tests/test_wii_staging.py --stock --new-accounts --desktop --desktop-menu
py -3.12 tests/test_wii_staging.py --stock --new-accounts --desktop --desktop-menu --unranked
```

Run one at a time. Add --pc-host or --wii-host to either command to
select a role without changing the matchmaker. The harness assigns the
two staging accounts using the upstream UUID digest ordering and checks
the assigned port. Omitting --desktop-menu tests lobby connectivity only.
The installed client runs with its own temporary profile, copied plugin
and a private test login. Its default desktop panic handling allows
logging the upstream Wi-Fi CSS warnings at 801491e8 and 80145bb8.
Unexpected desktop warnings and Wii memory faults fail the test.
The Wii side uses stock Dolphin with MMU enabled and a staging plugin.
It bypasses the normal Wii menu using a test selection. The desktop side
uses the actual online menu, including the Direct code keypad. No public
queue is used. The 457-byte key comparison targets the installed 0.2.26 Windows
client with the tested P+ image, ordinary GC singles, no custom modes,
no restoration, a 120-frame start and countdown input version 2.
The current upstream checkout masks a display bit that the installed
client does not. A matching menu and key do not prove synchronized play.
Run tests/test_wii_menu_key.py against upstream for 4096 generated
P+ layouts and tests/test_desktop_setup.py for negative controls.

These setup-only results predate the PC-hosted gameplay work above.
Never acknowledge the barrier with a peer-supplied hash or prefix.


## Pad thread and early input at 05:22 Phoenix

The controller thread can now publish a suggestion after P+ processing
without contending for the game thread's UDP queue. The network worker
prioritizes committed input. Each peer measures prediction against
repeating the last pad on exactly the same raw received frames. These
measurements include packets that may already have arrived. They measure
byte agreement, not how many frames a game must roll back.

* directPadPass and unrankedPadPassJitter both finished on the new path.
* directControlJitter finished on frame 1363 with 370 relay drops.
  By tick 1200, repeat-last missed 805 and 888 times. Suggestions missed
  327 and 364. Worst confirmed-input waits were 128 and 131 ms.
* --stock --game --new-accounts --classic uses an emulated GC controller
  against an emulated Classic Controller. mixedControllers finished on
  frame 1434 with controller type 1 and no error on the Classic side.
  One peak wait was 450 ms. This is not a latency acceptance pass.
* mixedEarlyJitter added --unranked --jitter. The Classic side committed
  and enqueued 837 early inputs by tick 1200. Both clients agreed on all
  85 in-match poses and Game Set at 1339 under 386 relay drops. Port 2
  won 2 stocks to 0. Both account sessions per player showed the correct
  win and badges. Two clients measured peak waits of 119 and 114 ms.
  The early counter measures local queue publication, not remote arrival.
  Check the mixedEarlyJitter traces in stock-results.json. The early
  queue test covers 10000 commits and duplicate receiver deliveries.

The staging early window uses the current loop timestamp as its due time
and one pending opportunity. It still needs the real negotiated schedule,
second-window handling, exact midpoint sampling and confirmation against
desktop gameplay. No fighter rollback yet. The earlier telemetry below
predates the new pad-thread transport. Scripts are under PPOnline/tests.
Stock game results continue to use private temporary credentials only.

## Controller sampling at 05:14 Phoenix

Run --stock --game --new-accounts --controllers. Both disposable profiles
use Dolphin timer expressions with background input enabled. The first
attempt with no focus produced no stick changes and failed as intended.
The next Direct run read independently changing GC slots in the real
pad thread after P+ processing and before restoring confirmed input.
Through tick 1200 the peers saw 1209 and 1207 reads, 1177 and 1027
axis changes and 749 and 717 accepted suggestions. Both reached Game Set
at 1540 with stocks 0 and 1. The 99 pose samples agreed. The server
recorded one port 2 win and both badges across all four sessions.
See directControllerHistory. The Windows runner is now in tests with
BO_HIDDEN_RUNNER optional. Keep temporary captures local.

Prediction ran alongside confirmed lockstep. At tick 1200 the estimated
pads differed from confirmed inputs 933 and 1066 times on continuously
moving analog sticks. The game did not roll those frames back. Suggestions
were sent at game ticks. Earlier submission and midpoint scheduling,
replay and performance measurements remain necessary. No testing with
physical controller hardware yet.

## Recorded game results at 05:10 Phoenix

--stock --game --new-accounts --unranked --jitter passed on the local
upstream accounts service and matchmaker. The relay dropped 826 packets.
Both clients captured 3 stocks each with damage 8 and 3 at frame 3814.
The harness compared both reports and used the assigned ports to record
port 2 as the winner. Two users with two sessions each saw the correct
one-win score, non-ranked mode and Wii platform after a duplicate retry.
Logging out of each game session preserved PC access. See
unrankedHistoryJitter. Only the private fixture submits through the host
test runner. A console still needs a production reporting path. The
endpoint name includes ranked for every mode. Only Direct and Unranked
tickets are supported. Test scoring with tests/test_stock_stats.py.

The release target includes one companion SD setup followed by authenticated
automatic updates and recovery on console. Deliver the finished build to
the owner, Seimy and the owner's brother through their established channels
after the hardware and gameplay gates. Do not distribute experimental RELs.

## Account integration at 05:02 Phoenix

--stock --game --new-accounts passed Direct on two new accounts via
signup, file mail verification, netplay code setup and login on isolated
upstream services. The fixture now uses the issued connect codes. The
test kept two account sessions per user through Game Set and CSS, then
verified independent game logout and continued PC access. See
directNewAccounts in stock-results.json. History equality alone can
mean two empty histories. Check actual report delivery separately.
The optional launcher patch opens the existing login and signup dialog
from Mod Versions. PC credentials are never sent to the card installer.
The setup UI, account, login form and mod version suites passed 36 tests.
The rebuilt companion passed its hidden smoke test and four unit tests.
The published preview 2 predates these changes.

## Pad thread regression at 05:00 Phoenix

Sarahkittyy's desktop rollback notes describe a race between the main loop
and controller polling. The staging port now restores confirmed slots on
return from P+ updateLow and clears the raw queue flag for gameplay.
unrankedAnchor and directAnchorJitter in stock-results.json both reached
Game Set at 3814 and returned to CSS with 251 matching in-game fighter
and pose observations, 124 RNG/serial samples and 30 rolling input hashes
per pair. Direct also used the loopback relay with 15-45 ms delay each way
and 756 dropped packets. These are scripted one-minute timed stock fixtures
with two native clients in stock Dolphin. Waiting for confirmed input
costs time. This does not establish rollback or desktop interoperability.

Run `py -3.12 -B game-code/PPOnline/tests/test_match_evidence.py` in the
private repo. The checker now ignores frozen counters after Game Set and
rejects conflicting duplicates and missing samples on both peers.
Use --stock --game with optional --unranked, --jitter and --new-accounts.
Rebuild staging and regenerate both cards together after fixture changes.
Temporary credentials are only for isolated staging. All game profiles
are disposable. The new companion uses the desktop fallback palette and
credits Sarahkittyy and Seimy, as does the optional launcher setup dialog.

**Historical failure at 04:53 Phoenix time.** The Unranked stock pair failed
position parity. Both reached Game Set at 3814 and returned to CSS.
All 30 input hashes, 124 RNG and serial samples and 253 stock and damage
samples matched, but 18 of 256 pose samples differed. Port 0 first differed
at sample 3330 on X (c0f77898 vs bf715020). Actions also differ later.
The first differing sample only bounds the onset. Direct ran before pose
logging was added and is unverified under the stricter test.

Replay the failure from the private repo root with Python 3.12, no ISO
or account required. Expect a ValueError at (3330, 0). This checks saved
telemetry only. Never regenerate the expected trace from a failing run.

```python
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, 'game-code/PPOnline/tests')
from check_match import compare
with tempfile.TemporaryDirectory() as tmp:
    for i, rows in enumerate(json.loads(Path('stock-results.json').read_text())['unrankedPose']):
        seat = Path(tmp, str(i))
        seat.mkdir()
        (seat / 'network.log').write_text(chr(10).join(rows), encoding='utf8')
    compare(Path(tmp))
```

## Updated results at 04:50 Phoenix time

The later Direct test directSync in stock-results.json supersedes the
countdown failure as the current baseline. Both emulated native clients
completed a scripted lockstep game on Battlefield through the local
Direct matchmaker with MMU enabled. Game Set at frame 3814 on both,
then back to CSS. All 30 rolling input hashes, 124 RNG and serial
samples and 253 fighter stock and damage samples matched. At frame 1,
the test exchanged counters, RNG, serial and frame delta on a reserved
fixture frame. There was no stage pointer at this point, so the optional
start-table sync did not run. This preliminary sync is fixture-specific.
Recheck position and action parity before treating this as deterministic.
Implement the real desktop sync exchange for PC interoperability.

Run tests/test_wii_gekko.py --matrix. The PC library and Wii Link passed
256 separately initialized sessions with distinct payloads, 61440 total
frames, 2758 packet drops and 4173 injected duplicates. See matrix.log.txt.
This is a transport test. Desktop gameplay crossplay and actual fighter
rollback have not passed. The newer Unranked build adds position and
action traces. check_match.py requires these too, so older logs without
pose fields will fail the newer check.

## Latest code

This branch is crossplay/input-session in seiiimy/brawl-online-wii. It merges
Seimy's wii-gekko-input b5977b4 and derives from wii-native 917d87a.
Use Sarahkittyy's upstream 8a80bbbc37117056c940709a917b05b4c3c7bb7d.
Apply wii-native.patch, wii-history.patch and wii-setup.patch separately as
needed. The game-code tree mirrors modified upstream files for review.
See HANDOFF.md, GEKKO.md, companion/README.md and desktop-results.json.

The separate Windows application preview 2 prepares the **offline** card
base. Both official Wii archives are pinned and tested. The launcher patch
adds Settings > Mod Versions > Prepare Wii SD card. Twenty launcher tests
passed with both complete cached ZIPs and the Wii history badge. No upstream
PR has been opened. Desktop Netplay uses NETPLAY.GCT. Console packages use
RSBE01.GCT. These are separate builds. Full and Lite archive installation
does not establish game data parity or physical boot compatibility.

## New work after the first handoff

WII_STAGING builds alone can drive a private two-Dolphin test from disposable
accounts. See game-code/PPOnline/tests/test_wii_staging.py. The stage fixture
uses a test-only file bo-test.bin on fresh virtual cards and local server ports.
Use stock Dolphin 2609b, US Rev 2 and the installed clean Netplay template.
The IOS UDP backend avoids inactive DWC sockets. Network heap only, no use of
the desktop allocator's IOS-reserved addresses. The latest staging REL built
at 421784 bytes and requested 449908 of 600000. Budget checks alone are
insufficient for costume and rollback memory.

- --stock or --stock --unranked tests the native mailbox, local matchmaking,
  ENet handoff, picks, setup, Gekko inputs and 600 frames of integer simulation.
  --jitter adds directional 15-45 ms packet delay and drops two consecutive
  packets of every 101. The repeat Unranked run dropped 182, confirmed 600
  per peer and cleaned up. It saw 3 and 0 window stalls. A peer receiving
  every pad early can correctly have zero corrections.
- --stock --scene loads the actual game using the playback CSS entry after
  the preliminary synthetic exercise. The old instant transition read
  0x0000001c at 0x806bf3b8. Delaying alone caused an MMU exception at
  0x801491e8 in the legacy Wi-Fi CSS path. See upstream docs/gameplay
  and docs/game-code.md near line 893. Using Versus selection data during
  playback in online_menu.cpp and allowing 45 CSS frames fixed the observed
  crash. Both stock instances reported two live fighters at frame 240 with
  MMU enabled. Keep invalid reads and exceptions as failures.
- --stock --game adds a Battlefield match, two scripted GameCube controllers,
  native Gekko transport and actual pad writes in the emulated game. It uses
  confirmed inputs with two frames of lead and wait-on-missing. This is
  lockstep. Fighter rollback remains unimplemented. The first run had matching
  pad hashes but a ten-frame offset, divergent final damage and a timeout.
  The original runner's success message for synthetic frames missed the fault.
  tests/check_match.py now checks gameplay independently.
- Staging hooks in online.cpp reproduce HLE_Misc.cpp pacing at 0x800172D0
  and 0x8001730C. They force one logic step per pass during the match.
  Seed the match RNG and serial counter as in GameplaySession.cpp.
  The second run aligned the first 1080 input ticks but had no full result.
  The first scMelee tick still exposes a previous menu counter. The current
  staging code waits for a countdown below 120 before consuming game pads.
  online_match.cpp now logs Game Set from the scene's operator rule.
  Require matching Game Set frames, return to CSS, aligned pad hashes,
  stocks and damage. These sampled traces are not full state checksums.
- Tests that already passed include one million Gekko confirmations and six
  million predicted pads, 700000 rollback fixture frames, 100000 timing and
  wire comparisons, 10000 RNG seed vectors and a 240-frame PC GekkoLib test.
  These are individual vectors and fixtures, not hundreds of crossplay games.
  Desktop-only harness results cover six finished games, 31710 matching
  checksums, 31630 matching pad samples and one recorded failed rematch
  followed by a successful longer-timeout retry.

## Remaining work in execution order

1. Repeat --stock --game --unranked and --stock --game with the same
   staging build. Keep the earlier frame 1680 damage failure as regression
   evidence. Instrument every frame around the first pose divergence and
   compare actual consumed controller slots, fighter identity and pointers,
   respawn, animation, timers and task order. Check for local pad overwrites
   after stagingMatch in online_match.cpp. Preserve mismatches even if both
   clients finish. Check missing and conflicting samples. Test both modes
   again with latency and loss using --game --jitter. The
   360-second local runner now detects completion. Supply a portable runner.
2. The --signup --signup-only test PASSED on a fresh local database using
   file-only mail delivery. Keep it in the regression suite.
   signup_flow.py was added to exercise the public API rather than SQL setup.
   Verify email gating, link reuse, connect code, wrong password, concurrent
   tokens and independent logout. Existing --check-badge passed for two login
   tokens, both histories and synthetic idempotent 2-1 reports. This does not
   establish a signed-in Wii UI or real game result reporting.
3. Wire the actual sign-in and pairing UI, logout, profile status, live rules
   and build identity into the non-staging Menu owner. Never ship staging
   fixture addresses or fake hashes. Expose a single active device handoff.
   Complete account lifecycle and menu tests through the actual frontend.
4. Replace the playback and scripted test setup with real CSS input, match
   setup, game barriers and authenticated lobby. Test Direct and Unranked
   against a real desktop client in isolated staging, then controlled Friends
   invitations, cancellations, disconnects, retries, requeue and rematches.
   Connect real game results, retry deduplication and Wii history identity.
5. Implement the real pad-thread sampling and timestamp windows. Connect
   earlyTarget, mid-frame suggestions and Gekko input prediction to the
   actual controller passes. Enforce the negotiated delay and upstream
   packet format. Retain an independent protocol comparison with real PC
   GekkoLib. Expand to hundreds of distinct reproducible scenarios with
   recorded parameters, outcomes and failure cases, including loss bursts,
   reorder, reconnect, several stages, fighters and both controller families.
6. Implement bounded game-state capture, dirty tracking, restore and replay
   callbacks for actual fighter simulation. The desktop region set is about
   60 MB, making seven full copies impossible on hardware. Measure dirty
   state, resource usage, task order, audio, presentation and replay costs.
   Prove real rollback with late input and deterministic state recovery
   before claiming Wii crossplay. Current tests do not establish this.
7. Verify Wii-specific codesets, loader and asset compatibility for each
   official release. Test the boot path with authorized local assets. Do
   not place a staging REL on a real card. Finish branded UI, verified
   self-update, recoverable installation, opt-in redacted log upload,
   accessible network diagnostics and isolated upgrade tests.
8. Keep updating the private branch and both Walter recipients. Publish the
   real hardware build only after the gates pass. Prepare upstream changes
   with test evidence and attribution. Record every hardware-only unknown
   explicitly. Do not transfer unresolved engineering as a user setup task.
