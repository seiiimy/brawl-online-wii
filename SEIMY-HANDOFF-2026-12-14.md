# Brawl Online Wii · Complete handoff for Seimy (and Astra) · Dec 14, 2026

This is the single handoff for the whole project. **Part A (Spanish)** is for you to test. **Parts B–F (English)** are the full technical handoff so you or Astra can finish everything. Paste the prompt at the end into Astra.

---

## A. Español: qué hay, qué funciona y qué probar

### Publicado ahora
| Qué | Versión | Estado |
|---|---|---|
| Brawl Online Wii Check | **20** | Publicado, descarga verificada |
| Juego online | **Game 4** | Publicado con Check 20 |
| Instalador Windows | `windows-setup-abacd0f` | En español, elige USB o disco, oculta el USB del juego |
| Solo USB sin SD | `usb-only-test-1` | Funciona en Dolphin sin SD, falta tu Wii |
| Canal de Wii (BOWP) | WAD | Funciona en Dolphin, falta Wii real |

### Arreglado hoy
1. **Pantalla negra al pulsar Play con USB.** Causa probable: el launcher "Z" (+ / Z en Wii Check). Ya no se ofrece desde Check 19. Si lo instalaste: Wii Check → Game info (1 / X) → "A: Review original launcher restore" → A.
2. **Revancha contra PC.** La Wii dejaba de entender al PC después del primer combate. Arreglado en Game 4.
3. **Instalador.** En español, tres pasos, y el USB del juego ya no aparece como SD.
4. **Solo USB.** Project+, los plugins y el online cargan todo desde el USB, sin SD (probado en Dolphin). Necesita cIOS 249 (d2x).

### Funciona (probado en Dolphin contra el PC normal 0.2.48)
- **Cuentas:** registro, email, inicio de sesión desde el companion, amigos y códigos Direct.
- **Direct por código, set completo con revancha.**
  - Dos combates, cada uno con 7.388 comprobaciones de personajes y 3.696 frames de mando, **sin ninguna diferencia**.
  - Rollback con pérdida y retraso de paquetes.
- **Selección de escenario:** ves el cursor del otro moverse, en la misma posición en las dos pantallas. Se juega el mismo escenario.
- **Selección de personaje:** ves el retrato y la elección del otro. La mano del rival no se mueve porque el PC normal no la envía, ni entre dos PCs.

### Todavía no probado
- **Nada en una Wii real todavía.** Tu prueba es la primera.
- **Unranked:** la prueba automática no elige personaje (problema del test, no del juego).
- **Solo USB:**
  - con USB, Wii Check todavía necesita SD para actualizar: por ahora no lo uses;
  - el ZIP ya trae Game 4.

### Solo USB, 4 pasos
1. Descarga `BrawlOnlineWii-USB.zip`: <https://github.com/seiiimy/brawl-online-wii/releases/tag/usb-only-test-1>
2. Copia TODO (apps, Project+, private) a la raíz del USB, junto a `wbfs`. Acepta reemplazar.
3. Saca la SD de la Wii.
4. Homebrew Channel → Project+ Launcher → Play. Si pregunta "Create save file", elige Yes.

No uses Wii Check sin SD: el paquete ya trae Game 4.

### Qué probar y reportar
1. Solo USB: ¿llegas al menú de Project+?
2. Direct por código contra alguien en PC, y la revancha.
3. Unranked contra alguien en PC.
4. Si falla: en qué pantalla, cuánto tiempo, y foto.

---

## B. Access and repository

- Private repo **seiiimy/brawl-online-wii** (owner seiiimy). Shared branch **`crossplay/input-session`**. Tip at handoff: `bf833b8` or later.
- **Astra and GitHub:** connect GitHub in Astra's settings as **seiiimy**. If Astra uses another GitHub user, add it under repo Settings → Collaborators with **Write**. Never paste tokens, passwords or signing keys anywhere.
- Read `AGENTS.md` (sync, publish, verify) before any push.
- **Publishing:** a push to `crossplay/input-session` that changes `console/**`, `gameplay/PPOnline.rel`, `game-code/PPOnline/include/wii/sparse_undo.h` or the workflow runs **Publish Wii**. It builds Check, signs, publishes to every console and verifies the live bytes. Docs-only and `companion/**` pushes do not publish. Windows installers are separate GitHub prereleases.
- **Upstream:** sarahkittyy/brawlonline.net at **580a5e2** (client 0.2.48). The port keeps `wii-native.patch` (applies cleanly to 580a5e2) and copies of the Wii sources under `game-code/`. Keep both in sync. Recheck upstream before each gameplay release.

## C. Everything done on Dec 14 (commits)

| Commit | What |
|---|---|
| `53307c6` | **Check 19**: + / Z rebuilt-launcher swap no longer offered (likely cause of the USB black screen). Game info restore kept. |
| `2155d1d`, `abacd0f` | **Installer**: "Where is your Brawl: USB / disc", Spanish on Spanish Windows, the drive holding Brawl is hidden from the SD list, plain message if picked. Releases `windows-setup-2155d1d`, `windows-setup-abacd0f`. |
| merge | Hero's lab `lab/dec13-usb-mode-tests` merged into the shared branch: player login, live logs, lab harness. |
| `bd068a6` | **Game 4 + Check 20** (release `wii-321-g4-c20`, run 49423862297, live bytes confirmed). Details below. |
| `bf833b8` | Astra handoff doc (superseded by this file). |

**Game 4 fixes** (`game-code/PPOnline/source/wii/`):
- `response.cpp` (parseRoom). After Game Set a stock PC host keeps last game's `init`, `setup` and `lock` in its state for a while, and sends no Wii hand pointer. The Wii used to drop the whole message (only accepted it with a hand), so it stopped hearing the PC (`room=4` Silent) and both timed out before the rematch. Now the stale parts are discarded (readPick already neutralises a stale lock) and the rest is accepted.
- `staging.cpp`. The rematch advance also runs on `SCREEN_ONLINE_BUSY` (the connected-set grid), not only `SCREEN_ONLINE_CSS`.
- The player path advances in `gameTick()` via `inScene("scSelctCharacter")`.
- Tests: `tests/test_wii_ticket.py` now expects "stale lock accepted, never applied" (code 5). All unit tests pass. The player module requests 518,044 bytes, below the 519,644-byte failure threshold.

**Other deliverables (not in the repo):**
- Wii channel `Brawl-Online-Wii-Channel.wad`, title BOWP, forwarder to `/apps/project+/boot.dol`. Built from the OpenShopChannel forwarder recipe with Brawl Online art. It installs and boots Project+ in Dolphin.
- USB-only work in progress: `usb-only/` (emulator patch, loader patcher, driver source, status).
- Wii channel builder: `tools/wii-channel/`. Lab build and test scripts: `tools/lab/`.

## D. Verified, and how

Stock Dolphin 2609b runs the Wii side. The **unmodified Brawl Online 0.2.48** PC client (unpacked from Sarah's official installer, account file excluded) runs the PC side. Isolated local accounts and matchmaking, with jitter and packet loss.

| Check | Result |
|---|---|
| Accounts (signup, verify, companion login, friends, Direct codes) | Pass |
| Direct by code, game 1 | 7,388 fighter checks, 0 differences. 3,696 controller frames, 0 mismatches. Rollback active. |
| Direct rematch, game 2 | Same, 0 differences. History and sessions agree. |
| Stage select cursors | Both sides draw the other's live cursor at the same position. Same stage loads. |
| Character select | Portraits and picks shown both ways. The stock PC never sends its CSS hand (not even PC to PC), so no moving hand cross-platform without a PC change. |
| PC warnings | Same set as stock PC vs stock PC, plus `0x806bf3b8` at stage select (a P+ 3.2.1 scene query). Wii's 120 boot warnings match a clean P+ boot. Not Wii faults. |

## E. Open work, in priority order, with how to finish each

1. **USB-only.** Passes in the emulated-USB Dolphin (see `usb-only/README.md`, release `usb-only-test-1`). Seimy tests on hardware. If it stops: black right after Play = launcher/loader; no P+ menus = GCT/driver; no online = Syringe/PPOnline. **Next:** make Wii Check USB-aware (it writes to `sd:/`) so USB-only players get updates.
   - Design: HBC runs BML from `usb:/apps/project+` (`boot.dol` and `boot.elf` = BML; HBC prefers `boot.elf`). `meta.xml` sets `codespath=usb:/project+`.
   - Patched `loader.dol` (Ocarina-search hook):
     - mounts USB and finds `RSBE01.GCT` on `usb1:`;
     - honours sdmode from USB;
     - opens `/dev/usb2` + UMS_INIT **after the last IOS reload and before ES_DIVerify**, and keeps the fd open. d2x cIOS 249 blocks `IOS_Open("/dev/usb2")` once a title runs (`ehci-module/loop.c`, `es-plugin/plugin.c`), but ioctls on an open fd still work.
   - `RSBE01.GCT` gets a C0 code (USB block driver) that replaces Brawl's PrFILE SD driver table at 0x8041F3B8. It finds the fd by probing UMS_GET_CAPACITY on fds 0..31 and uses 32-byte-aligned MEM2 bounce buffers. FPC, Syringe plugin scan and BOOST.GCT all follow it.
   - If it fails: the screen where it stops tells you the stage (black right after Play = launcher/loader; P+ menus missing = GCT/driver; online plugin missing = Syringe scan).
   - **Next:** make Wii Check USB-aware (it writes to `sd:/`), so USB-only players get updates.
2. **Real Wii test of Check 20 + Game 4:** title from USB, Direct + rematch vs PC, Unranked. Report Check/Game numbers, the last screen and any freeze. Use the opt-in live logs (companion → Enable live logs) on the same LAN.
3. **Unranked in Dolphin.** `Test-BrawlLocal.ps1 -Mode Training` fails because the scripted Wii never picks a character on the Unranked grid (the A pulse is once per 30 min). Fix the pad script / scripted START in `tests/stock_pair.py` (GCPadNew for training) or `online_menu.cpp` (`WII_TRAINING_TEST` block). Then require game set + history like Direct.
4. **More sets:** run stages 5 and 45 (one stage per run) and longer sets. Add `--lose-sync` and a Classic Controller run.
5. **Wii channel:** test BOWP on a real Wii Menu (a bad banner can brick the menu, so test first). Then decide whether to ship it.
6. **USB black screen confirmation:** on hardware, with the original launcher (not Z), Play from USB reaches the title screen.
7. **Cross-platform CSS hand:** only possible if PCs run a plugin that sends it. Out of scope with a stock PC.

## F. Reproduce the lab

Per `SEIMY-LOCAL-TESTS.md`:

- **Native source:** a clean worktree at upstream 580a5e2. Apply `wii-native.patch` and `wii-history.patch` (server part). Copy toolchains, `run/deps`, `run/postgres-portable` and `run/template-user`. `cargo build -p accounts -p mm -p mmclient`.
- **Module builds:** one copy per variant (player: `WII_NATIVE=1 WII_PLAYER=1 WII_STAGING=0`; training: `+WII_STAGING WII_PREDICT_TEST WII_SPARSE_AUDIT WII_CORRECTION_TEST WII_TRAINING_TEST`). Launch MSYS2 bash from PowerShell (not Git Bash) and set `PYTHON` to Python 3.12. Copy `dolphin/Externals/enet` and `xxhash` into each copy.
- **PC client:** stock 0.2.48 from `https://brawlonline.net/updates/launcher/Brawl-Online-Setup-0.2.48.exe` (sha512 in `latest.yml`). Extract with 7-Zip into a test folder: `resources/dolphin` → `Brawl Online/netplay`. Patch `resources/plugins/PPOnline.rel` onto `User/Wii/sd.raw`. Exclude `User/Online`. Set `APPDATA` to that folder for the test process only.
- **Direct set with rematch** (from `game-code/PPOnline`; env from `Test-BrawlLocal.ps1` plus `BO_INVITE_TEST=1 BO_SSS_WANDER=1`):
  `py -3.12 -u tests/mixed_matrix.py OUT --predict-test --full-set --rematch --check-companion --approach --jitter --wii-delay=-2 --private-bridge --wii-disc --desktop-host --friends --stages 1`
- Rules: one stage per run, one suite at a time (ports 55479, 18184, 43314–43315). All emulators run hidden and muted (`tests/scene_hidden.ps1`). Stop only your own processes.

## Rules

- Never put test or staging modules in `gameplay/`. Never force-push.
- Disposable test accounts only. No personal logins, no public queue automation, no Ranked.
- Keep the damaged original SD untouched. Keep Melee and Walter out of this repo.
- Credits stay: "Brawl Online by sarahkittyy" and "Wii port by Hero88go and Seimy".

## Prompt for Astra

> Take over Brawl Online Wii with Hero88go. Repo seiiimy/brawl-online-wii, branch crossplay/input-session. Read SEIMY-HANDOFF-2026-12-14.md and AGENTS.md completely first, connect GitHub as described in part B, and finish the open list in part E in order. Test in Dolphin with isolated accounts before any publish (part F), never publish test modules, and report what you verified versus what still needs a real Wii.
