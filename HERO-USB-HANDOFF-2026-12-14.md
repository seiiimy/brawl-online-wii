# Seimy → Hero88go · Wii Check 21 USB review · 2026-12-14

## Correction from Seimy — SD and USB were both connected

**Hardware status: mixed SD + USB failed. USB with the SD physically removed is still untested on this Wii.** **Seimy confirmed that the SD card was inserted and completely empty during both failures.** It was intended for saves but contained no files, including no Wii Check folder. This is Seimy’s report. The physical card was not independently inspected. Ordinary Brawl and Seimy's copy of Project M work. Project+ Launcher accepts Play, then the photographed exception appears after a short delay. The exact delay was not timed. Leave the SD unchanged.

### Storage selection — reproduced in Dolphin

Check 21 at 797de4e uses a fixed root `sd:/apps/brawl-wii-check` (console/main.cpp:20). Lines 690–699 only try the USB alias if the SD probe fails. A readable SD with no checker directory therefore prevents the fallback. The generic message at line 393 also covers a failed mount or chdir. The inherited WIP 82309f0 still gates remounting on SD probe failure. It does not address a readable SD that lacks the app folder.

| Offline Check 21 test | USB WRITE(10) | Files observed |
|---|---:|---|
| Earlier USB-only control, checker folder present | 10 | USB meta.xml and icon.png |
| USB with checker folder, SD without it | 0 | Both images unchanged, USB opened read/write and read |
| Checker folder on both | 0 | SD meta.xml version 21 and bo-icon.tmp, USB boot.dol only |

Two new 30-second trials used the previously compiled offline control, separate 128 MiB FAT32 images, patched Dolphin, isolated profiles, disabled folder sync and no physical devices. For reproduction use the existing control USB image setup plus a separate SD made with image.cjs in missing or control mode. Enable WiiSDCard and WiiSDCardAllowWrites and set WiiSDCardPath to the disposable SD image. Keep DOLPHIN_USB_STORAGE_IMAGE on the separate USB image. The last trial failed the complete icon check because the temporary file remained after termination. It demonstrates destination selection only. The simulated SD lacked the checker directory but contained an empty apps directory. The result supports SD priority as the likely explanation for Wii Check going offline with Seimy’s empty card. The cause of the separate Play exception remains unknown.

### Play exception — not reproduced

The package passes `codespath=usb:/project+`. The loader translates that path to usb1: (usb-only/scripts/patch_loader.py). The in-game code replaces the SD driver table and checks SD insertion state (usb-only/usbdrv/usbdrv.c, usbfs_install). This is separate from the checker's mount logic. Card presence is a variable to isolate, not a proven crash cause. Normal Brawl and Project M working do not verify this loader or the USB handoff. No changes to software, media or cIOS in this investigation.

**Future diagnostic comparison, with Seimy's agreement:** power off, remove the SD without modifying it, keep the same USB and port, and record Check and Play independently. Do not create or overwrite saves for this comparison. Record the last visible screen and full register dump if it recurs. No general release until hardware validation.

## BLOCKED — first physical Wii test failed · Seimy, 2026-12-14

**Do not roll out the USB-only add-on or promote the WIP.** This hardware report supersedes the earlier pending status. Two failures were photographed with both SD and USB connected. A common cause has not been established.

1. **Wii Check launches, then reports offline.** Screen text: “No Wii Check folder on the SD card.” / “Offline only.” / “Check SD and reopen Wii Check.” The right edge cuts off the full version number. Check 21 was installed and the five files were verified on the stick before removal. The generic message is shown when `mounted && chdir(root)==0` is false. It does not prove the directory is missing or that an SD card is mandatory. On 797de4e the USB fallback requires successful fatInitDefault, a failed SD statvfs and a successful USB statvfs. 82309f0 changes these conditions but has not been verified on this console.
2. **Project+ Launcher → Play → exception before confirmed title screen.** SRR0 `0x800264ec`, DAR `0x00000020`. LR Save column in display order: `00000000 80027288 8057f2b0 8002e618 80017788 8001735c`. Stack addresses: `805b4dc0 805b4df0 805b4e70 805b4ea0 805b4ed0 805b4ef0`. Last back chain: `805b4fb0`. The fault PC falls outside the on-disk text ranges of the tested boot.dol and loader.dol. Runtime relocation and injected code remain possible. No module attribution without symbols and runtime evidence. Direct, rematch and Unranked were not reached.

**Earlier proposed work, deferred:** Use a separate lab build. Show IOS version, fatInitDefault result, SD/USB probes, remount result and chdir errno on screen before any network or write. Compare 797de4e and 82309f0 with the same stick and port, no SD. For Play, collect the complete exception header, GPRs and LR, identify the game revision, verify the selected load method and existing cIOS version, then map SRR0 and saved return addresses. Check WBFS file streaming and the loader-to-driver USB handoff separately. Preserve the player's setup. Do not format, reinstall cIOS, replace the launcher or publish a test binary on this evidence.

## Review notes for Hero88go and the next agent

Read AGENTS.md, SEIMY-HANDOFF-2026-12-14.md and this update first. This branch starts at Hero's WIP 82309f0. Its inherited console/main.cpp and animated channel tooling are **not** new changes from Seimy's test. Review the handoff commit against 82309f0. Do not merge this branch into crossplay/input-session as a bundle. That could publish the inherited console change to all players. Production was 797de4e (Check 21 / Game 4) at review time. No new build or release was published.

**Earlier emulator decision:** keep Check 21 in production and hold USB-only distribution. Both builds wrote metadata when the directory existed. Only the WIP was run without the directory. This does not establish why Hero's original run failed. Preserve the WIP for cases where fatInitDefault returns false. In particular, run that path with a delayed USB mount before considering a release.

**Physical USB:** backed up the launcher, GCT, four core menu assets and plugin locally. Added only the five files below in a previously absent apps/brawl-wii-check directory. Re-read the five hashes and verified the signed receipt directly against the stick. Existing files stayed identical. The first console test failed as recorded above. To undo before first boot, move just that new folder off the drive. Preserve any subsequent local changes or pairing files.

| File | Bytes | SHA-256 |
|---|---:|---|
| boot.dol | 913952 | f3f2e407be6042319aaacc1cd44fccd208049eca3d0a835fd818289c83e5399c |
| game.bwg | 474156 | de8a2c97c0638413b9982af12d63e14c6481c0a844fbfba85615df5b77e77c52 |
| game.ver | 4 | 1bc5d0e3df0ea12c4d0078668d14924f95106bbe173e196de50fe13a900b0937 |
| icon.png | 6252 | db7a685609d8ac9ebdd75e17ec4250eFD512b494b4419ec59483b0eba96cc415 |
| meta.xml | 260 | ed4eb44babf342c3a8adf2db992c738e0210b3d2f6a7eca2298428f427508897 |

### Reproduction kit

Copy the four files from tools/lab/usb-check-21 into a short, disposable Windows lab folder outside the checkout. Use Node 24, Windows PowerShell, 7-Zip and MSVC with Windows SDK, CMake and Ninja. Keep all images, binaries, SDK files, pairing data, logs and screenshots private. The scripts assume the following lab layout.

- native/dolphin built as above with the patched Dolphin fork. Use usb-only/scripts/build_dolphin.ps1 with its source path adjusted. The binary should be native/dolphin/build/release/x64/Binaries/Dolphin.exe.
- port/console/menus.h from this checkout. Copy the patched game-code/PPOnline/tests/scene_hidden.ps1 to the lab root. Run each invocation in a fresh PowerShell process, hidden and muted, one at a time. No accounts, public queue or Ranked.
- Set BO_USB_PACKAGE to an extracted usb-only-test-1 directory containing Project+ and apps. Never use a physical drive as an image.
- For control-offline.dol and remount-offline.dol, build the console sources separately at 797de4e and 82309f0 using console/build.sh with CHECK_BUILD=21, SDK and compiler environment from .github/workflows/publish-wii.yml. In disposable copies only, set the host in console/direct.h to 127.0.0.1 and supply a 32-byte zero-filled channel array in console/build/channel.h. Never distribute these lab binaries. Do not invoke the publishing workflow.
- For signed/boot.dol use the official Check 21 installed by the updater, matching the hash above. This binary contacts the official update service. Only run the usb21 test when the releases still match. It starts with an empty plugin slot in the virtual USB, not a user's installation.
- Run `powershell -NoProfile -File check.ps1 -Variant control`, then repeat separately with remount and missing. Expect ten USB WRITE(10) operations for each populated test in our run, zero for missing. Check the log for actual read/write mounting and boot evidence. The minimal FAT reader is only for these generated fixtures.
- Run `powershell -NoProfile -File check.ps1 -Variant usb21`. Save the printed tag. Extract the resulting RAW using `7z x -tFAT TAG.raw -oextracted`. Run `node verify.cjs extracted` and `powershell -NoProfile -File package.ps1 -Extracted extracted`. The packager includes only the checker directory. Compare file hashes since ZIP timestamps can vary. The release asset game.bwg (BWG1, 474112 bytes) must never replace the installed receipt (BWR1, 474156 bytes).
- Run `powershell -NoProfile -File check.ps1 -Variant usb21 -Reopen TAG`. Compare both RAW hashes and inspect the second log. The original test produced zero additional USB writes. Recheck the extracted files with verify.cjs.
- These scripts are adapted from the lab run. The image checks, receipt verification and packager were rerun locally. The portable PowerShell runner was syntax-checked, not rerun end to end after path cleanup.

### Next actions

1. On a real Wii with d2x 249 and no SD, record Homebrew launch, Check and Game numbers, last visible screen, title, Direct versus normal PC, rematch, then Unranked. Keep the original damaged SD untouched.
2. Test a future signed checker self-update on a disposable USB image. The verified USB download was Game 4, not a checker self-update. Investigate the SD FAT discrepancy separately. Do not republish Check 21 to trigger a test.
3. If hardware passes, integrate the five verified files into the separate USB package with receipt validation before replacing anything. Keep the existing package and published branches unchanged until reviewed.
4. Animated channel hardware validation, Unranked scripted character selection and the remaining longer sets from the previous handoff are still open.

## Wii Check sin SD — resultados para Seimy y Hero88go

Laboratorio local, 14 de diciembre de 2026. No se publicó ninguna versión.

## Resultado

Check 21 oficial instaló Game 4 en una imagen USB FAT32 de 128 MiB sin SD en Dolphin. Al reabrir la instalación en otro perfil, la imagen conservó exactamente el mismo SHA-256 y el registro mostró cero órdenes USB WRITE(10). Los archivos de menú, launcher, GCT y plugin revisados del USB de Seimy coinciden con los usados en la prueba.

## Cómo repetir

1. Partir del código de Dolphin en 580a5e2494506cda3887b03735cd043a7a032003. Aplicar usb-only/dolphin-usb-storage.patch de 82309f0 y compilar con el preset ninja-release-x64 de Hero. Usar perfiles desechables, ocultos y silenciados. Establecer DOLPHIN_STOCK_LAUNCHER=1, DOLPHIN_USB_STORAGE_IMAGE en una copia de la imagen, WiiSDCard=False y sincronización SD desactivada.
2. Para comparar el montaje, compilar 797de4e y 82309f0 con build-tools-1, versión 21, canal de laboratorio sin credenciales y destino 127.0.0.1. Se usó Linux en QEMU y se adaptó la sintaxis de arrays de Bash a argumentos posicionales de BusyBox. Con apps/brawl-wii-check/boot.dol presente, ambos crearon meta.xml e icon.png y registraron diez órdenes de escritura cada uno. Sin el directorio, 82309f0 registró cero. El ejecutable se inició directamente en Dolphin.
3. Para probar la entrega oficial, se actualizó Check 11 en una SD virtual desechable con el actualizador integrado. La copia anterior quedó intacta y el marcador indicó 21. Las dos FAT de esa SD difirieron en una entrada tras el cierre forzado del emulador. No se reutilizó esa imagen como USB. El ejecutable instalado por el actualizador se copió a una imagen USB nueva.
4. Incluir el boot.dol del launcher USB, RSBE01.GCT, los cuatro archivos principales de console/menus.h y Project+/pf/plugins vacío. Ejecutar Check 21 oficial con el servicio de actualizaciones, sin cuentas ni emparejamiento. Extraer los resultados, verificar las dos FAT, la firma P-256 de Game 4, su hash publicado y la igualdad del plugin con usb-only-test-1. Repetir en otro perfil con una copia de la imagen resultante.

## Qué empaquetar

Incluir apps/brawl-wii-check con boot.dol oficial, icon.png, meta.xml, game.ver y game.bwg. Este último es el comprobante de instalación generado por el actualizador. El archivo de descarga del mismo nombre tiene otro formato. El comprobante debe coincidir con PPOnline.rel. Si el plugin existe sin comprobante, console/game.h protege la instalación y puede impedir la actualización. El complemento solo corresponde a usb-only-test-1 con el plugin exacto de Game 4.

| Archivo o imagen | SHA-256 |
|---|---|
| SDK concatenado | b470e4a44bd66788ba23b0aa63e6e8c2b514c6f1a677ec9ed155b0838717eade |
| boot.dol instalado por Check 11 | f3f2e407be6042319aaacc1cd44fccd208049eca3d0a835fd818289c83e5399c |
| Game 4 en formato de publicación reconstruido desde el comprobante | cbabd1853d1354447c2132cdbe39c7564c8025d644331d9d4e41c8d9fe942b1e |
| PPOnline.rel | 2e19b4a5508d24a12802bdb386f69f00bbf5a869d23e64e7c8e2f198304ef572 |
| Imagen USB después de instalar y después de reabrir | e3278cde810e0b719dc5def2d446b8c0830df630aab8db99862ba6ee044e621b |
| ZIP del complemento | c21f60542a7dc6805fd6e151515637fadce9e4dace75521ed12a47f4e2c7a874 |

## Límites

Las capturas del escritorio oculto quedaron negras. La evidencia procede del registro USB y de los archivos. La ausencia de la carpeta reproduce el síntoma, pero desconocemos el contenido de la imagen original de Hero. No se demostró una ventaja del remontaje experimental. Quedan pendientes la actualización del propio Check desde USB a una versión posterior, el arranque desde Homebrew Channel en Wii real, la pantalla de título, Direct y revancha. Probar en una copia del USB. No sustituir una instalación personalizada.

Brawl Online by sarahkittyy · Wii port by Hero88go and Seimy

