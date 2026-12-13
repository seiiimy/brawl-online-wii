# Hero · Publicación de Wii Check y recuperación de Project+ 3.2.1

[PR 2](https://github.com/seiiimy/brawl-online-wii/pull/2) · [Código revisado](https://github.com/seiiimy/brawl-online-wii/commit/e12b98cc68d3650ee8522b8cce877fda520b8a69) · [Notas de ingeniería](https://github.com/seiiimy/brawl-online-wii/blob/fix/brawl-media-check/SD-REPAIR.md)

**Estado actual: borrador sin publicar.** Rama `fix/brawl-media-check` contra `crossplay/input-session`. Base revisada `a36c5dcee29df2bb6a74d2f37bafcace91d7c7ca`. No se ha desplegado el Worker ni se ha firmado una versión nueva. El último punto de referencia documental es Game 3 y Wii Check 7. Confirmar el canal real antes de elegir números.

## Para el agente de Hero

Trabaja desde la PC autorizada para firmar. Conserva los cambios de los colaboradores. Revisa el PR y compara las ramas remotas antes de integrar. Si avanzaron, registra el nuevo commit y repite las pruebas afectadas. No publiques desde la rama de pruebas. No se debe usar la SD que presentó WinError 123. No solicites ni compartas claves, copias de tarjetas, imágenes del juego o archivos de emparejamiento.

```powershell
git status -sb
git fetch origin
git log --left-right --oneline origin/crossplay/input-session...origin/fix/brawl-media-check
git diff --stat origin/crossplay/input-session...origin/fix/brawl-media-check
[Security.Cryptography.CngKey]::Exists("BrawlOnlineWii.Check.Release.1")
```

La comprobación de Windows debe devolver True en el perfil original. Si falta la clave, usa la máquina correcta. No ejecutes `-Initialize`. Mantén la configuración privada del único Worker existente y el material de canal local. No hay que cambiar el servidor de cuentas ni Walter.

## Qué se entrega

- Windows reconoce cabeceras ISO y WBFS en unidades extraíbles. La reparación se elige después de seleccionar USB o disco, la SD y la edición correcta. Hace copia, valida el ZIP oficial, añade archivos ausentes y verifica de nuevo. No vuelve a emparejar. Una discrepancia detiene el proceso. No se instala sobre una unidad que parezca contener el juego.
- Wii Check examina volúmenes FAT montados y pregunta al lector si hay un disco. US indica cabecera RSBE01, other indica otra cabecera Wii, ? significa lectura incompleta o medio no disponible y - significa que no encontró coincidencia. El lector no identifica el título. El escaneo tiene un límite de 512 entradas por volumen.
- La reparación por internet reconoce 17 recursos comunes. La validación de arranque sigue limitada a HUD, entrenamiento, módulo y menú principal. Si falta alguno, A permite recuperar los ausentes. Con el plugin verificado, 2 en Wii Remote o Y en GameCube revisa otros 13 recursos, incluidos personajes, escenarios, eventos y título. La revisión es de solo lectura. Si hay faltantes, muestra la cantidad y los KB. A confirma y B cancela. Una personalización, carpeta ausente o temporal sin validar bloquea solo el grupo afectado. Los 13 opcionales no bloquean el control de arranque. Si se corta la corriente, conservar la SD y revisar la copia. Hay que reabrir Wii Check al terminar.
- La página local bilingüe `companion/Brawl-SD-Test.html` usa el loader.dol original verificado. Permite revisar una ISO o seleccionar el .wbfs junto a sus partes .wbf1, .wbf2 y sucesivas. Informa partes vacías, repetidas o con saltos. La secuencia de nombres no demuestra que esté la última parte. Genera un ZIP privado con una entrada independiente de Homebrew Channel. No incluir el ZIP generado en la publicación. El arranque SD es una hipótesis experimental y no cambia el launcher oficial. Un archivo de 4 GiB o más no cabe en FAT32.
- El Worker usa BWM1, rangos fijos del ZIP Lite y comprobación SHA-256. Reutiliza un recurso público verificado en memoria por instancia activa. La Wii vuelve a verificar cada archivo antes y después de renombrarlo. La caché no es persistente.

## Recuperación reforzada

- Antes de confirmar, Wii Check calcula los KB pendientes y consulta el espacio libre por clúster, con margen para directorios. Tras confirmar vuelve a comprobar archivos, espacio y posiciones de reanudación. Si el inventario cambió, se detiene. A no debe autorizar un grupo distinto al mostrado.
- Se permiten tres intentos por bloque de hasta 512 KiB. Cada bloque se compara con su propia huella SHA-256 incluida en el checker antes de escribir. Después se sincroniza y se cierra el archivo. Al final se verifica la huella completa antes y después del cambio de nombre.
- Si falla la red, reabrir Wii Check y confirmar de nuevo el mismo grupo. Para los 13 adicionales volver a pulsar 2/Y. Solo se reutiliza un .bwpart si todo su contenido coincide con bloques oficiales completos en el orden esperado. Si ya está completo y verificado, no necesita otra descarga. No se truncan temporales existentes.
- Si aparece Partial kept, SD write failed o Read-back failed, conservar la tarjeta, detener las escrituras y revisar la copia de seguridad desde el PC. Una parte cortada a mitad de escritura, vacía o alterada no puede reanudarse de forma automática. El sistema no repara daños de FAT32. Si aparece Rescan SD, comprobar la tarjeta antes de volver a confirmar.
- Windows vuelve a comprobar la unidad y el destino antes de publicar cada archivo. Si detecta un cambio puede dejar un temporal sin borrar para evitar escribir en la unidad equivocada.

## Evidencia obtenida en Windows

Pasaron 23 pruebas de detección, guía y reparación con dependencias de interfaz simuladas, más 6 de prepublicación con firmas y canal simulados. Pasaron los detectores C++ de escritorio y las pruebas de interrupción, archivo alterado, bloqueo tardío y temporal previo. Se compararon 17 recursos de Lite y Full byte a byte a partir de rangos oficiales. Se reconstruyeron 38 partes (17 419 267 bytes) mediante C++ de escritorio y se cotejaron las respuestas locales del Worker con los originales. Hubo 17 lecturas en la prueba de caché en una sola instancia. Coincidieron las 17 huellas del cliente y del servidor. Pasaron los 38 puntos de interrupción simulada con los bytes oficiales en Windows. En cada caso el siguiente intento solicitó el bloque pendiente y terminó con los 17 archivos idénticos, sin temporales sobrantes. Se utilizó SHA-256 de Windows y se simuló la red. Se probaron también falta de espacio, error de sincronización, cambio de plan y modificación de un temporal. Los cortes físicos y el comportamiento de libfat siguen pendientes. Se comprobó la reutilización de caché y el rechazo de datos dañados. Se probó el protocolo del Worker con claves de prueba y las rutas anteriores de actualización e informes. Se validaron cabeceras sintéticas y el ZIP experimental con el cargador oficial. Quedan pendientes los ZIP completos, ejecutar la interfaz de la consola, la prueba en el Worker desplegado y el arranque físico. Estas comprobaciones locales no garantizan compatibilidad en la Wii.

## Pruebas necesarias en la PC de publicación

Usa Python 3.12, Node 22 o posterior, compilador C++ anfitrión, devkitPPC, libogc, libfat, BearSSL para Wii y el checkout separado de Sarah con submódulos. Ejecuta desde la raíz del repositorio. Sustituye los valores entre signos de menor y mayor por rutas reales. La primera invocación del publicador sin --release comprueba compatibilidad con upstream.

```powershell
py -3.12 -m unittest discover -s companion
py -3.12 companion/publish_wii.py "<SARAH_CLONE>"
py -3.12 console/run_repair_matrix.py "<ZIP_LITE_OFICIAL>"
Push-Location companion
node sd_test.mjs
Pop-Location
py -3.12 worker/verify_catalog.py --lite "<ZIP_LITE_OFICIAL>" --full "<ZIP_FULL_OFICIAL>"
Push-Location worker
node test_worker.mjs
node test_assets.mjs "<ZIP_LITE_OFICIAL>"
Pop-Location
```

La matriz requiere un compilador C++17 de Windows con bcrypt (MinGW g++ o añadir --compiler zig c++). Solo usa directorios temporales, nunca una tarjeta. La ejecución local utilizó los intervalos verificados en lugar del ZIP completo. El comando de Hero exige el ZIP completo y comprueba su SHA-256.

Compila `console/test_media.cpp` y `console/test_repair.cpp` con C++17 y aserciones habilitadas. Ejecuta `py -3.12 console/run_media.py "<EXE_MEDIA>"`. Ejecuta el segundo binario solo en una carpeta temporal nueva y vacía. Prueba el Worker aislado antes del despliegue. Valida HTTP 206, redirecciones, deflate-raw, tiempo y memoria reales, incluido el menú de 5 MB. Verifica que la respuesta cabe en el protocolo y que los clientes anteriores siguen actualizando sin enviar informes si no han dado consentimiento.

## Matriz mínima para registrar resultados

| Prueba | Evidencia a guardar |
|---|---|
| Wii física con disco solo, USB solo y ambos conectados | Detección y arranque habitual de Project+, versión de plugin y pantalla final. Probar también lector vacío y disco de otro título. |
| SD experimental de repuesto | Sin USB ni disco. Usar RSBE01 bajo wbfs. Probar WBFS dividido conservando todas las partes e imagen compatible si se dispone de ella. Verificar que carga Project+ y su plugin. Si solo abre Brawl, marcar fallo. |
| Lite y Full | Probar cada grupo por separado y ambos consecutivamente. Cancelar con B y comparar el inventario. Repetir con A. Confirmar que un menú de personajes personalizado bloquea solo la reparación opcional. Verificar hashes tras reabrir y comprobar que no se reinstalan los archivos recuperados. |
| Protección | Archivo personalizado, directorio ausente, temporal válido e inválido, poco espacio, pérdida de red y cambio de unidad. Comprobar fsync, reanudación real al reabrir, y que el contador de descarga disminuye. Comparar inventario antes y después. Cortes de energía solo en imagen desechable. |
| Windows | Probar EXE empaquetado con --smoke, edición incorrecta, copia fallida, tarjeta con juego, recuperación y ejecución sin conexión. |
| Dolphin y Wii | Migración desde el checker publicado, relanzamiento, rechazo de firma inválida y downgrade, plugin sin cambios. Conservar resultados separados. |

Por caso registrar fecha UTC, commit, versión, medio, resultado, primer error y evidencia saneada. No anunciar compatibilidad física sin una prueba real. Si el acceso SD falla se puede excluir la herramienta experimental de la distribución y conservar USB/disco.

## Construcción, firma y publicación

1. Integra el código revisado en `crossplay/input-session` sin descartar cambios. Determina el contador activo consultando `channel.current(b"BWC1")` y `channel.current(b"BWG1")` desde companion. Usa el mismo game.bwg firmado que sirve producción. No recompiles el juego para esta actualización. El nuevo contador de Wii Check debe ser mayor que el publicado. El valor 7 en los archivos de origen sigue siendo la referencia anterior.
2. Alinea el contador de compilación CHECK_BUILD, el valor por defecto de console/build.sh y console/main.cpp, la versión explícita de firma, VERSION y META en companion/console_check.py, etiquetas y notas. Genera los recursos con console/ui_assets.ps1. Compila console/build.sh en MSYS2 con BO_SOURCE, BEARSSL_SRC y BEARSSL_WII configurados. Usa `console/sign.ps1 -Version N` desde PowerShell para el boot.dol final. El firmador comprueba la clave pública y crea boot.sig. No reutilices el número de un build ya distribuido.
3. Construye checker.bwc concatenando BWC1, contador de 32 bits big-endian, boot.sig de 64 bytes y boot.dol. Actualiza el pin SHA-256 de boot.sig seguido de boot.dol en companion/console_check.py. El preflight de este PR supone que el EXE incluye ese mismo checker. Empaqueta los recursos firmados, licencia, logo.png, game.bwg y NOTICES.txt. Verifica la nueva aplicación Windows y la actualización de Wii por separado.
4. Prepara fuera de Git una carpeta con checker.bwc, game.bwg, NOTICES.txt, dist/BrawlWiiSetupCheck.exe y notes.md con los SHA-256. Los opcionales son dist/BrawlWiiRecover.exe y BrawlWii-Mac-Manual.zip. No anuncies compatibilidad de macOS sin probarla. No incluyas credenciales ni datos de prueba. Guarda los cambios de versión y pines en un commit y verifica que el árbol esté limpio.
5. Desde la raíz, ejecuta el control de solo lectura. Comprueba las firmas con Windows, los archivos locales, las versiones, las notas y el canal vigente. Si hay diferencias, resuélvelas antes de continuar.

```powershell
py -3.12 companion/hero_check.py "<CANDIDATE>" --compare-live
```

6. Solo con las validaciones completadas, ejecuta el publicador existente desde la rama de desarrollo limpia. Este comando publica en producción.

```powershell
py -3.12 companion/publish_wii.py "<SARAH_CLONE>" --release "<CANDIDATE>"
```

7. El comando empuja la rama, despliega el Worker, coteja los bytes y crea la prerelease de GitHub. No es una operación atómica. Ante un fallo comprueba ambos destinos antes de reintentar. Si el canal ya avanzó, el control previo rechazará repetir contador. No fuerces un downgrade ni una firma nueva con el mismo número. Para una corrección usa un contador superior.
8. Confirma que GitHub y el canal sirven exactamente los paquetes previstos. Prueba la descarga real y el segundo arranque en tarjeta de prueba. Para verify_game_update.py --live-feed usa dos versiones históricas distintas y válidas de Game, con la actual como destino. Ese test no acredita la migración de Wii Check. Devuelve enlace de versión, commit final, hashes, resultados físicos, incidencias y límites. Las consolas no actualizan el EXE de Windows.
