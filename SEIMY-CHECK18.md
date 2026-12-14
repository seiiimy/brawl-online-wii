# Seimy and Astra | Wii Check 18

## Live gameplay logging update

[Private development files](https://github.com/seiiimy/brawl-online-wii/releases/tag/dev-live-logs-1) include a Windows companion and an unsigned player REL for isolated development. The current signed Game 3 cannot send these reports. Leave your existing Wii installation alone until a compatible signed gameplay release. The earlier ba000ea file below predates live logging.

1. With a compatible game installed, select the Project+ SD card in the Windows companion. Keep backup on.
2. Choose Wii Check > Enable live logs. Confirm once, then eject safely. Only the logging preference is added under Project+/pf/plugins/bo-live.bin. Existing pairing with another PC is preserved.
3. Keep the companion's Wii Check window open on the same private network while playing. Open logs shows the folder. If the PC changes LAN address, repeat the pairing step. Choose Disable with the card connected to stop future transmissions. Closing the window stops reception.

Logs are local to the paired PC in %LOCALAPPDATA%\BrawlWii\check\live.jsonl and live-previous.jsonl. Each file rotates at roughly 1 MiB. The stream uses UDP 43282 on the private LAN. It is unencrypted. The pairing marker filters unrelated traffic, and these reports should be treated as diagnostic hints. It never sends chat, names, button presses, passwords, session keys or raw memory. No automatic forwarding to Hero or Walter. Share only the last few events if needed.

The plugin starts checking at the main menu. It records screen, frame count, connection and room states, corrections and simulation failures. During play it sends a sample about every two seconds and on state changes. If it stops, check the last received sample. A freeze, closing the game, and network loss can look the same. There is no crash dump or boot trace before the main menu.

For Astra, follow [the isolated login test](SEIMY-LOCAL-TESTS.md#interactive-player-login). The final test used a disposable account and received 8 reports in stock Dolphin, 7 after connection. Counters advanced and login was accepted. The run logged 120 warnings. A full online battle with live logging and physical hardware remain unverified. The native player build requests 518044 bytes, below the earlier observed 519644-byte failure threshold. Confirm costume loading and match entry before release. Use Test-PlayerLogin.ps1 -Source C:\BrawlLab\native -BuildPlayerOnly for an unsigned native candidate. This switch skips the emulator run. Never publish the loopback test file.

## On your Wii

1. Leave the SD card and USB connected. Open Homebrew Channel ? Brawl Online Wii Check with internet.
2. Let it update. If necessary press Minus on Wii Remote or L on GameCube. When asked, exit with HOME or START and reopen the same app.
3. Check for Wii Check 18 and Game 3. If you started on an older version, repeat until current. Leave Project+ Update alone.

That confirms the updater. Game 3 is the menu preview. A black screen after pressing Play in the Project+ USB launcher is a separate open issue. Keep custom files. Do not reinstall or format. See [USB diagnostics](USB-PLAY-CHECK.md). If it fails, report the version, selected load method, USB detection and the last visible screen. Never send your card image, account profile or pairing files.

## Start a new agent session

Use the private repository seiiimy/brawl-online-wii. Fetch first and check git status. Keep existing changes. Develop on a short branch based on lab/dec13-usb-mode-tests. Push commits as you work so both agents see them. Use separate clean worktrees for development and publication. Check remote history before pushing. Never force push.

* Shared release commit 2007593 added hosted gameplay signing. [Publish Wii run](https://github.com/seiiimy/brawl-online-wii/actions/runs/49194631069) and [release](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c18). Verified in stock Dolphin 2609b using a fresh Project+ 3.2.1 Lite image. Live 17 ? 18, reopen, Game 3. Both payloads matched the signed files. Existing installations use the on-launch internet check. No physical Wii verified here.
* [Developer plugin](https://github.com/seiiimy/brawl-online-wii/releases/tag/dev-player-ba000ea) is unsigned. Source ba000ea. SHA256 425b32cafe36bfe214866eb7a2a4e3ed7adf9aebf77001d0580a32fedece5ac7. Use for isolated development only. Do not copy it to your console. Built from upstream 580a5e2494506cda3887b03735cd043a7a032003 plus wii-native.patch. Use the patch, since the port tree contains only selected source files. 517516 bytes required of 600000. See [local environment and build](SEIMY-LOCAL-TESTS.md).
* Earlier staging Direct and Unranked runs reached the match and returned to character select. Those runs used scripted controls, older code and a patched PC peer. Check [evidence](DEC13-LOCAL.md). Do not treat those runs as player-build results.

## Finish player validation

1. Recheck the client.yml release number, game-code, core and server protocol against upstream. The player build targets 0.2.48, netcode 2. Inspect source/wii/player.cpp, dwc_udp.cpp, ticket.cpp, response.cpp, menu.cpp and staging.cpp in the patched checkout. The production plugin targets the public matchmaking server. Keep automated games on isolated loopback services. Use the local test harness for disposable accounts and controlled peers. It does not yet exercise the interactive player path end to end.
2. Run [the local player login check](SEIMY-LOCAL-TESTS.md#interactive-player-login). The first stock Dolphin run passed disposable signup, email verification, both account sessions and the plugin's actual Hello response. The isolated build substitutes loopback for public DNS and adds diagnostic output. The test creates a profile directly in a temporary image. It does not verify the physical Link Wii UI, live account service or matchmaking with a real PC. Verify rejection, retry after connection loss, cleanup on exit and a controlled production login. No public automated queues or Ranked.
3. Verify Direct and private Unranked, both character choices, moving hands, stage selection, training, real controllers, early/mid input correction, synchronized results and rematch. Check chat, friends, concurrent desktop login and history separately. Moving hands previously used a PC patch. Stock peer parity, production history, full rollback, chat, USB boot and gameplay crash reporting remain unproven. A passing checker test does not prove game behavior.
4. Future player setup uses companion Account ? sign in or create account and verify email ? Link Wii on a private card. The companion requires an installed signed player plugin and receipt. Game 3 is deliberately refused. A reusable game key is stored in plain text in Project+/pf/plugins/bo-player.bin. Unlink Wii before sharing the card. PC sign-out does not remove the link. No remote first-time account pairing is implemented.

## Publish once verified

Hero or Seimy can publish from their own GitHub account. No local signing key is required. In a clean crossplay/input-session worktree pull with --ff-only. Integrate only reviewed changes. Put the tested interactive binary at gameplay/PPOnline.rel and commit that exact file with git add -f -- gameplay/PPOnline.rel. Push to crossplay/input-session. This is a shared release for every compatible Wii. Do not push the unverified developer build here.

GitHub Actions Publish Wii checks the module, builds the checker and requests signatures from the hosted service. Changed plugin bytes advance the game version. A push of source alone does not compile or ship a new game. Check the workflow for your exact SHA and verify the live package comparison and GitHub release before announcing. Check 18 and later ask for BWG2. Older clients stay on Game 3 until they update the checker. The first signed Game 4 rollout and rollback after an interrupted Game 4 install still need verification. Do not replace worker/game.bin, change signing keys or disable signature checks.
