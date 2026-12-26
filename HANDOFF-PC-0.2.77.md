# Wii support for PC 0.2.77

[Game 15 and launcher v55](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g15-c55) are live for Project+ Wii 3.2.1. Both signatures verified and both payloads matched the live update service. The game also matched the independent rebuild.

The Wii plugin follows PC commit 41240e3622081c7bf3190ba360336395034ffae8. It requests 591,476 of 592,000 bytes. A second build from the exported patch matched the SHA-256 in gameplay/upstream.json.

## Changes since Game 14

- Carry the PC match initialization fixes for stage objects, fighter records and reusable memory to Wii.
- Accept the ledge grab limit and Ice Climbers rules, including the Meta Knight exception. Apply the timeout result before sudden death.
- Allow time for late input from departing players. Retry the last-frame exchange when a reply is lost.
- Expand the room connection pool from 24 to 40 KiB after reproducing exhaustion in a four-player room.
- Keep the preferred drive's error when neither SD nor USB can start the game.

## Evidence

On 0.2.77, compare.py passed 126,119 cases. match_memory.py passed 12,000 heap layouts, 576,000 task IDs and 12,000 fighter resets. room_burst.py completed all 3,072 bursts at 40 KiB. The 24 KiB control failed on the first. The launcher passed the media and download UI suites.

The PC changes from 0.2.76 to 0.2.77 touched the launcher, harness, website and docs. The Wii gameplay source change between these candidates is the version sent on sign-in. The following results are from 0.2.76.

- Private Dolphin crossplay against the official PC client passed 16 games with 12,328 matching frame comparisons. These covered Direct, Unranked, a best of three with each host, three- and four-player free-for-all and the Ice Climbers clause.
- The separate GekkoNet test passed 2,520 simulated matches with 6,174,752 matching checksums.
- The launcher signed in with the dedicated test account and an emulated Wii U adapter.

## Follow-up checks

Run the official 0.2.77 client against a private Wii test build. Repeat the partner-code and team rooms, rule changes, equal-stock ledge timeout, chat and rejoin, best of five and four-player departure with loss. Several attempts under host load timed out. The PC launcher grouped the reconnect history correctly by set ID, but the interrupted run still needs a clean repeat.

Four players can predict one frame or wait for inputs when snapshot memory is short. Hardware speed, first start after updating, the channel, sign-in and a physical adapter still need console checks. Ranked remains disabled. This build targets Project+ only.
