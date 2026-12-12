# Guard absent Wi-Fi menu records in Brawl Online

Proposed desktop change for Sarahkittyy's brawlonline.net at
`8a80bbbc37117056c940709a917b05b4c3c7bb7d`. The separate patch
`desktop-wifi.patch` changes only PPOnline's netmenu.cpp. The Wii tests,
launcher, matchmaking, account services and protocol are independent of
this change. It has not been submitted upstream or installed for users.

## Issue and fix

The Wi-Fi menu runs without a complete original WFC session. On character
select and on return from a match, some callers can have a missing record.
The proposed hooks keep the original operations for populated records.
A missing record yields an unset value, skips a write, or returns from
the record update before the stack frame is created. Logging remains on.

| Desktop warning PC | When the record is absent |
| --- | --- |
| 801491e8 | Skip the result store |
| 80145bb8 | Return zero to the existing status comparison |
| 800ccebc | Return a clear flag |
| 8014bfb8 | Return at function entry 8014bf68 before either update path |
| 800cf748 | Skip the state store |
| 800cd284 | Skip the flag store |

The simple hooks use r12 and CTR as elsewhere in NetMenu. Each site may
change CR0 before a compare, call or return. The patch adds six hooks.
Review address compatibility separately for other builds and mods.

## Reproduction

Build two disposable copies of the pinned upstream source with identical
submodules and toolchains. Keep the upstream desktop build separate from
the staging Wii build. On the second desktop copy only, from its root, run

```sh
git apply --check ../desktop-wifi.patch
git apply ../desktop-wifi.patch
WII_NATIVE=0 sh game-code/build.sh
```

Run the same build command on the unmodified control. Save the two
PPOnline.rel files separately. The candidate requested 284,624 bytes and
the control requested 284,272 bytes. Both link checks passed.

To exercise the candidate's compiled instructions, install Unicorn 2.1.4
in an isolated Python environment. From the upstream root, pass
`game-code/PPOnline/PPOnlineMain.elf` to the Wii repo's
`game-code/PPOnline/tests/verify_desktop_wifi.py`. Leave assertions enabled.
3,072 cases passed with low memory unmapped. This checks memory changes,
general registers except r12, the stack, the link register and return PCs
for both missing and populated records. It does not emulate every caller.

For the mixed test use the Wii staging harness with its existing desktop
and stock Dolphin environment, isolated accounts, local services and a
private game copy. Set BO_COMPANION_DIR to the companion source folder.
From the staging tree's game-code/PPOnline directory, run once per REL,
using a new output folder each time

```sh
python tests/mixed_matrix.py <output> --desktop-test-rel <desktop.rel> \
  --rematch --heap-audit --classic --check-companion --approach \
  --stop-on-native-fault --stages 45
```

The harness writes to disposable cards only. Omitting --desktop-test-rel
uses the installed plugin. Keep the two configurations distinct in reports.
For Friends and Direct replace stage 45 with 5 and add
`--desktop-host --friends --jitter --lose-sync`.

## Observations

A controlled Unranked match and rematch with the unmodified desktop
plugin from this revision reproduced all six warnings and failed the
strict check. The candidate completed both games with zero warnings.
The directly launched candidate run used the same game flags as the
matrix control and logged 6,916 fighter comparisons and 3,462 controller
comparisons. The desktop resimulated 91 controller samples. Histories,
badges and independent sign-out passed. The installed release was untouched.

The candidate also passed the desktop-hosted Friends Direct match and
rematch with 6,850 fighter and 3,429 input comparisons, 609 relay drops
and three withheld synchronization replies. No desktop memory warnings
were logged. See desktop-wifi-results.json for build hashes and counts.

These runs used Classic timing and emulated PowerPC on loopback. No
inference is made about the earlier intermittent Direct warning at
806bf3b8, other games or stages, live Wii rollback or retail hardware.
