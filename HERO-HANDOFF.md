# Handoff para Hero y su agente · 14 de diciembre de 2026

**Última entrega verificada al corte: [Wii Check 18 / Game 3](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c18).** Sigue pendiente reproducir en consola la pantalla negra tras Play. La prueba de menú de Game 3 continúa sin cambios. No se ha demostrado que la actualización de Check 10 causara el fallo.

## Novedades de Hero desde el handoff anterior

- **Check 17.** [720472b](https://github.com/seiiimy/brawl-online-wii/commit/720472b7bb30ae095e21e8e31808bb6dd56d8041) añadió la traducción al inglés, conservó el menú lateral y las opciones de recuperación, separó las comprobaciones de disco y USB y añadió Brawl USB Play como acceso experimental de Homebrew. El generador de Play ahora limita la recarga de IOS a USB y detiene el arranque si la versión o la recarga fallan. Esta parte se compila aparte.
- **Check 18.** [2007593](https://github.com/seiiimy/brawl-online-wii/commit/2007593ffa900b287ad730af62c51cc8f179446c) actualizó el protocolo del verificador, las herramientas de PC, el código del servidor, las pruebas y Publish Wii. Permite distribuir por separado un futuro módulo de juego firmado. Los clientes anteriores conservan Game 3. El cambio en el código del servidor no acredita por sí solo un despliegue independiente del worker.
- **Regla para el siguiente agente.** Leer [AGENTS.md](AGENTS.md) en `crossplay/input-session`. Conservar cambios locales e integrar los de ambos autores. Mantener las pruebas fuera de `gameplay/`. No modificar `gameplay/PPOnline.rel` para una actualización de interfaz. Usar el publicador alojado, comprobar SHA, bytes en servicio y etiqueta. Sin firma local ni force push. La [prueba original](https://github.com/seiiimy/brawl-online-wii/actions/runs/49059872269) corresponde a Check 12.

## Prueba prioritaria en Wii

1. Abrir Wii Check con internet y verificar el número dentro de la aplicación. Si pide reiniciar, salir con HOME o START y volver a entrar. Usar − o L para repetir la consulta. Dejar SD y USB conectados.
2. Con una copia de prueba y Brawl estadounidense RSBE01, retirar el disco y mantener el mismo puerto, unidad y mando. La opción USB Play requiere verificación sin errores, loader válido, una sola copia USB reconocida y completa y unos 3 MB libres en SD. Si ya existe el acceso, comprobarlo en Homebrew. No sobrescribir una instalación personalizada.
3. Si aparece **USB Play**, pulsar A para revisar y A para confirmar o B para cancelar. Salir y abrir **Brawl USB Play** en Homebrew. Este acceso usa el cargador local y evita el menú de Project+. Mantiene el lanzador original y sus ajustes. No habilita informes automáticos de Play.
4. Comparar con Play desde Project+ en USB y Auto por separado, primero directamente y luego tras salir de Check. Si funciona solo el acceso directo, revisar argumentos, región y cierre del launcher. Si ambos fallan, revisar también cargador y medios. Anotar por separado el borde rojo al salir. No usar Project+ Update para actualizar Wii Check.
5. El [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) sigue en borrador y GitHub indicó conflictos tras los cambios de Hero. Antes de integrarlo, comparar ambas versiones del generador de Play y sus pruebas. Evitar duplicar el acceso USB publicado con la prueba que recopila diagnósticos. Revisar el consentimiento, la cola y el receptor por separado. No enviar registros completos ni rutas privadas.

## Últimas 24 horas de la revisión del 14 de diciembre

Ventana fija del 13/12 a las 10:33 al 14/12 a las 10:33, hora de Lima (UTC−5). Las horas de entrega proceden del paso de comprobación de bytes de Publish Wii. La tabla de commits al final cubre también el período solicitado el día anterior.

| Hora de Lima del 13/12 | Versión y prueba | Qué llegó al canal |
|---|---|---|
| 11:20:35 | [Check 14](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c14) · [Actions](https://github.com/seiiimy/brawl-online-wii/actions/runs/49133362712) | Diagnóstico previo, archivos divididos, progreso y estética de Check 10. El diseño de Project+ quedó como código opcional. |
| 14:54:04 | [Check 15](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c15) · [Actions](https://github.com/seiiimy/brawl-online-wii/actions/runs/49156081221) | Comprobación separada de boot.dol y loader.dol, recuperación local verificada y cierre de volúmenes, controles y vídeo al salir. |
| 15:36:19 | [Check 16](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c16) · [Actions](https://github.com/seiiimy/brawl-online-wii/actions/runs/49160598994) | Menú simplificado, porcentaje, verificación, icono y versión de Homebrew. |
| 19:08:14 | [Check 17](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c17) · [Actions](https://github.com/seiiimy/brawl-online-wii/actions/runs/49182916955) | Acceso USB experimental separado y revisión de controles. |
| 20:53:24 | [Check 18](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c18) · [Actions](https://github.com/seiiimy/brawl-online-wii/actions/runs/49194631069) | Canal de juego compatible con actualizaciones firmadas independientes. Game 3 se mantuvo. |

El código de cada etiqueta coincide con el SHA de su ejecución. Huellas SHA-256 de Wii Check 18 y Game 3.

- `checker.bwc` — `8714181185d413ad6bdc8185999983a7202915e04bbe7c33b7257a7d0aa90799`
- `game.bwg` — `9ede3d188b42a9221396cc11db6eae9d54932e808fcf38c5d26cb1be24a021bf`

## Trabajo local y decisiones de distribución

- Se revisaron las pantallas de Play, Settings y Wii Check. Se recuperó el estilo verde, azul y turquesa de Check 10 y se simplificó la navegación tomando como referencia Melee Unlocked. Las vistas previas de escritorio y el ZIP clásico fueron materiales de diseño. No instalarlos como actualización de consola.
- El prototipo de Project+ probó confirmación de valores predeterminados, salida sin escritura cuando no hay cambios, ajustes específicos de Wii sin cambiar Dolphin y recuperación de archivos tras errores. Conservar copias .bo-old y .bo-new si se interrumpe una escritura.
- [PR #4](https://github.com/seiiimy/brawl-online-wii/pull/4) y [PR #5](https://github.com/seiiimy/brawl-online-wii/pull/5) se integraron. Para la entrega pública se extrajo solo la interfaz de Check 16 en el [PR #7](https://github.com/seiiimy/brawl-online-wii/pull/7). El [PR #8](https://github.com/seiiimy/brawl-online-wii/pull/8) actualizó la documentación, archivó las instrucciones antiguas y se sincronizó el borrador. Después Hero añadió Check 17 y 18. El instalador de PC y los informes del borrador requieren revisión propia.
- El candidato de informes registra etapas localmente y prevé enviar categorías con consentimiento al volver a abrir Check, hasta ocho intentos pendientes y siete días de retención en el receptor propuesto. No hay evidencia de un informe real de la consola afectada.

### Pruebas por revisión

| Revisión | Resultado y alcance |
|---|---|
| Ensayo largo de escritorio del 13/12 | 50 min de transferencias, 5.832 casos, 1.944 completos y 3.888 fallos previstos, 21.909 cuadros. En paralelo, 40 min de navegación, 144.000 cuadros, 80.263 entradas, 19.244 acciones de volver y 265 confirmaciones de restauración. |
| Ajustes y recuperación | 81 combinaciones, restauración de dos originales al interrumpir cada uno de cuatro renombrados y 38 interrupciones sobre 17 recursos sintéticos. |
| Borrador #6 del 13/12 | 116 casos de descarga, 39 completos y 77 fallos previstos en 684 cuadros. Menú durante 3.600 cuadros con 1.952 entradas. Play por menú con 28 casos de referencia y 34 del candidato. Se comprobaron lecturas parciales, consentimiento, cola, reintento y acuses. |
| Check 16 aislado | Entradas de ambos mandos, actualización, reversión, recuperación y 18 casos de descarga. Sin el envío de etapas de Play. |
| Repetición local del 14/12 sobre 2007593 | Pasaron run_update_screen.py y run_download_ui.py con 6 transferencias completas y 12 rechazos previstos en 101 cuadros. test_play.py pasó 28 casos de referencia y 40 del candidato en cada menú, protegido y rediseñado. La referencia reproduce el salto pese al error de IOS. Los casos se repiten entre menús. |
| Límites | Archivos y hardware simulados, salto final sustituido. Sin verificación física de Play, de los márgenes del televisor, del refresco de la ficha de Homebrew ni del cierre. |

## Handoff anterior · referencia histórica de Check 16

Las instrucciones y cifras de este apartado corresponden al 13/12 antes de la intervención de Hero. Para la entrega vigente al corte y la prueba USB, usar los apartados anteriores.


**Prioridad.** Aislar la pantalla negra al pulsar Play en Project+ con Brawl en USB. El menú de Project+ sí abre. El jugador recuerda que funcionaba antes de Check 10. Falta identificar el primer cambio que falla. Registrar por separado el borde rojo al salir de Wii Check.

### Qué está publicado

| Referencia | Resultado |
| --- | --- |
| Rama compartida | `crossplay/input-session` |
| [Wii Check 16](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c16) | [PR #7](https://github.com/seiiimy/brawl-online-wii/pull/7) · [código publicado](https://github.com/seiiimy/brawl-online-wii/commit/a2e9038764149e1deb0b62d4e2afc0159c796ab2) |
| [Publish Wii](https://github.com/seiiimy/brawl-online-wii/actions/runs/49160598994) | El 13 de diciembre el publicador comparó los bytes servidos con el paquete generado y confirmó Game 3 sin cambios. |
| SHA-256 de checker.bwc | `c5928b3f18795ff0d1fe321be5f3f5fdb1cd5f7018fcd39c01c4eaed7e7dfccd` |

Check 16 incluye el menú en una columna, progreso y verificación de descargas, y actualización de icon.png y meta.xml al abrir el verificador y tras una actualización verificada. Conserva el icono anterior en bo-icon.bak cuando corresponde. La versión del instalador de PC se gestiona aparte. Companion 16 es otra entrega.

Para actualizar, abrir Homebrew Channel → Brawl Online Wii Check con conexión. Dejar SD y USB conectados. Si lo solicita, salir con HOME o START y volver a abrir hasta que indique la versión actual. Para repetir la consulta usar − o L. Comprobar la versión dentro de Wii Check y luego la ficha de Homebrew. Evitar Project+ Update para esta prueba.

### Qué sigue en revisión

El [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) en `fix/wii-update-status-usb` conserva el trabajo experimental. Consultar la [guía técnica](https://github.com/seiiimy/brawl-online-wii/blob/fix/wii-update-status-usb/HERO-REVIEW.md) y el [diseño de informes](https://github.com/seiiimy/brawl-online-wii/blob/fix/wii-update-status-usb/launcher-ui/PLAY-TRACE.md). Mantenerlo como borrador. No volver a publicar el menú por separado.

- Check 16 no instala un launcher nuevo, el botón de prueba USB ni los informes de Play. El candidato de Play se genera aparte. El publicador tampoco despliega el worker ni el instalador de PC.
- En simulación se reprodujeron un cierre duplicado de WPAD, un salto al cargador tras fallar la recarga de IOS y la aceptación de un cargador truncado. El diagnóstico podía clasificar una lectura parcial como correcta. Falta demostrar si alguno explica el bloqueo físico.
- La selección regional puede preferir otro GCT a RSBE01 si hay varios. Registrar la región real y el ID seleccionado sin borrar archivos.
- El envío de etapas requiere consentimiento separado. Revisar el receptor por separado, sin subir archivos de depuración completos, rutas o identificadores. Conservar el funcionamiento sin conexión.

### Orden de revisión

1. Leer [AGENTS.md](AGENTS.md). Revisar estado local, conservar cambios y actualizar referencias de origin. Comparar el borrador con la rama compartida. Seguir [USB-PLAY-CHECK.md](USB-PLAY-CHECK.md) y los comandos de la guía técnica.
2. Confirmar en TV el menú, ambos mandos, porcentaje, reinicio, versión e icono de Homebrew. Los ensayos en PC cubrieron navegación, actualización, reversión y 18 casos de descarga, incluidos 12 rechazos esperados.
3. Probar el arranque directo desde Homebrew y después de cerrar Wii Check. Usar una copia de prueba, el mismo puerto, unidad y mando. Comparar USB y Auto por separado. Registrar versión y hashes del launcher y loader antes de cambiar nada.
4. Comparar el launcher protegido y el candidato con el mismo menú. En cada menú se ejecutaron 28 casos de referencia y 34 del candidato. El salto final se simuló. Solo una prueba física puede confirmar que se llega a jugar en la consola afectada.
5. Dejar resultados en el PR y separar cualquier cambio de arranque, receptor o instalador antes de decidir su publicación. Sin cambios a Game 3, SDK, firma ni workflows.

| Build y hashes | Directo o tras Check | Método y región | Última etapa | ¿Llegó al juego? | Salida y reintento |
| --- | --- | --- | --- | --- | --- |
| Pendiente de Wii física | | | | | |

[Archivo de pruebas de recuperación del PR #2](HERO-HANDOFF-PR2.md). El procedimiento de firma local que aparece allí quedó obsoleto.

## Registro verificable de cambios

Se recorrió el historial de `crossplay/input-session` hasta [2007593](https://github.com/seiiimy/brawl-online-wii/commit/2007593ffa900b287ad730af62c51cc8f179446c), las ramas integradas y el [borrador #6 al corte](https://github.com/seiiimy/brawl-online-wii/commit/b7d2c25cdb140495e1d6a6f34be2727542c28c3a). Cada SHA aparece una vez. El título original permite encontrar el diff. La hora indica el commit registrado por GitHub, no la publicación en consola. Las fusiones tienen entrada propia. Las filas de PR #6 corresponden al borrador. Los archivos locales y las pruebas sin commit se resumen arriba.

### Últimas 24 horas del corte del 14/12 · 17 commits

| Lima (UTC−5) | Cuenta | Historial | Cambio original y enlace al diff |
|---|---|---|---|
| 12-13 20:52:50 | Hero88go | Compartida | [2007593f](https://github.com/seiiimy/brawl-online-wii/commit/2007593ffa900b287ad730af62c51cc8f179446c) Deliver separately signed gameplay through Wii Check from either maintainer push |
| 12-13 17:45:51 | Hero88go | Compartida | [720472b7](https://github.com/seiiimy/brawl-online-wii/commit/720472b7bb30ae095e21e8e31808bb6dd56d8041) Separate disc and USB launch checks and preserve the Wii sidebar and recovery options |
| 12-13 16:31:53 | seiiimy | [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) | [b7d2c25c](https://github.com/seiiimy/brawl-online-wii/commit/b7d2c25cdb140495e1d6a6f34be2727542c28c3a) Merge shared Check 16 and Hero documentation into the experimental Play branch |
| 12-13 16:31:36 | seiiimy | Compartida | [09d719d2](https://github.com/seiiimy/brawl-online-wii/commit/09d719d2f993f38742683d0c5a0000e6e736a5a2) Merge pull request #8 from seiiimy/docs/hero-check16-handoff |
| 12-13 16:31:16 | seiiimy | [PR #8](https://github.com/seiiimy/brawl-online-wii/pull/8) | [777bafde](https://github.com/seiiimy/brawl-online-wii/commit/777bafdecd116b3b7183c1e2a75c667f994125a4) Document Check 16 for Hero and archive the original recovery checklist |
| 12-13 15:35:48 | seiiimy | Compartida | [a2e90387](https://github.com/seiiimy/brawl-online-wii/commit/a2e9038764149e1deb0b62d4e2afc0159c796ab2) Merge pull request #7 from seiiimy/fix/wii-update-status-usb-ui-only |
| 12-13 15:35:15 | seiiimy | [PR #7](https://github.com/seiiimy/brawl-online-wii/pull/7) | [3ecc259c](https://github.com/seiiimy/brawl-online-wii/commit/3ecc259ce1c193ffaf3073e96da78cb960955993) Simplify Wii Check navigation, show download progress and refresh the Homebrew icon and version |
| 12-13 15:31:01 | seiiimy | [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) | [f928e3fe](https://github.com/seiiimy/brawl-online-wii/commit/f928e3fe408ad2a2768e7c406cec47e047cbd030) Document Play findings, host coverage and physical Wii review plan for Hero |
| 12-13 15:28:16 | seiiimy | [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) | [97fba16c](https://github.com/seiiimy/brawl-online-wii/commit/97fba16cb2554dde0d6cf261c683dfb65de511ca) Simulate Project+ Play through loader handoff and isolate shutdown and reload fixes for testing |
| 12-13 15:20:42 | seiiimy | [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) | [777a7544](https://github.com/seiiimy/brawl-online-wii/commit/777a7544467a58d86007a282b1bcaf4303010c64) Use a single-column Wii Check menu and refresh Homebrew version and icon after verified updates |
| 12-13 15:11:14 | seiiimy | [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) | [3a621cc9](https://github.com/seiiimy/brawl-online-wii/commit/3a621cc94d11f4f8dd327facb6d8f2c1fc38f594) Simplify Wii Check navigation and show download size, percentage and verification stages |
| 12-13 15:04:48 | seiiimy | [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) | [3efc3372](https://github.com/seiiimy/brawl-online-wii/commit/3efc337273e0a537974e6970e9605b792fde963e) Offer an on-console US USB boot comparison and collect only fresh debug categories on reopen |
| 12-13 14:58:40 | seiiimy | [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) | [2fd5a596](https://github.com/seiiimy/brawl-online-wii/commit/2fd5a596fe3758bfd22763caa30f277fb209e03f) Stage opt-in Project+ Play diagnostics for review with offline SD retry and limited retention |
| 12-13 14:53:38 | seiiimy | Compartida | [6e5e590a](https://github.com/seiiimy/brawl-online-wii/commit/6e5e590a6d03a77fafb82f2d0ab524ad00481b3e) Merge pull request #5 from seiiimy/fix/wii-update-status-usb |
| 12-13 14:50:24 | seiiimy | [PR #5](https://github.com/seiiimy/brawl-online-wii/pull/5) | [b0e2d136](https://github.com/seiiimy/brawl-online-wii/commit/b0e2d136359c355c02c8d339a4e474fb29873f9a) Check Project+ boot and loader separately, offer verified local recovery and clean up on exit |
| 12-13 11:20:09 | seiiimy | Compartida | [975325b1](https://github.com/seiiimy/brawl-online-wii/commit/975325b131d4f720af646f39916210bd22ad91b0) Merge pull request #4 from seiiimy/fix/wii-update-status-usb |
| 12-13 11:17:54 | seiiimy | [PR #4](https://github.com/seiiimy/brawl-online-wii/pull/4) | [7d3fef18](https://github.com/seiiimy/brawl-online-wii/commit/7d3fef18f1c88515cecf3a1a91ee7aa6ca64fa8e) Restore Wii Check 10 styling across Setup and the optional Project+ launcher |

### Registro anterior · 99 commits adicionales

Desde el 12/12/2026 a las 16:32:54 hasta el inicio de la tabla anterior, hora de Lima. Así queda cubierta también la ventana solicitada el 13/12, sin repetir su tramo común. Incluye el [PR #2](https://github.com/seiiimy/brawl-online-wii/pull/2) de recuperación, el [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) de actualización, la migración y las pruebas de Hero. Las instrucciones de firma local de esos commits son históricas.

| Lima (UTC−5) | Cuenta | Historial | Cambio original y enlace al diff |
|---|---|---|---|
| 12-13 10:27:19 | seiiimy | [PR #4](https://github.com/seiiimy/brawl-online-wii/pull/4) | [5476ce9b](https://github.com/seiiimy/brawl-online-wii/commit/5476ce9b427941a9057149b4e396ea380c59c356) Confirm resets and stage platform-specific Project+ settings with rollback tests |
| 12-13 10:27:09 | seiiimy | [PR #4](https://github.com/seiiimy/brawl-online-wii/pull/4) | [6b555fc1](https://github.com/seiiimy/brawl-online-wii/commit/6b555fc1dc110dc5a93663a13504a3b685103887) Clarify Wii Check prompts, preserve display contrast and test repair interruptions |
| 12-13 10:00:27 | seiiimy | [PR #4](https://github.com/seiiimy/brawl-online-wii/pull/4) | [997e590a](https://github.com/seiiimy/brawl-online-wii/commit/997e590ab272aa3b35b428c6a2e320f72f9e00df) Integrate Check 13 method-aware USB diagnostics and add an optional Project+ launcher graphics overlay |
| 12-12 22:20:10 | Hero88go | Compartida | [2d761b89](https://github.com/seiiimy/brawl-online-wii/commit/2d761b89e455e6e0f401e8a58816292ed0c65902) Show saved Project+ load method above SD and USB results on Wii Check |
| 12-12 22:12:43 | Hero88go | Compartida | [ee7e4ef5](https://github.com/seiiimy/brawl-online-wii/commit/ee7e4ef5f7f9b604c7a6d0b04d186216437b0626) Validate companion 17 and the original-key Check 11 bootstrap on macOS |
| 12-12 22:12:04 | Hero88go | Compartida | [eb9033bd](https://github.com/seiiimy/brawl-online-wii/commit/eb9033bdbba1eda28445402d685eea2ead4b66f3) Verify both publisher identities, retain legacy migration and guide first-time setup in three steps |
| 12-12 22:09:42 | seiiimy | [PR #4](https://github.com/seiiimy/brawl-online-wii/pull/4) | [cb21fa5b](https://github.com/seiiimy/brawl-online-wii/commit/cb21fa5bcfec26236a5971892de0590d7d255b96) Keep shared update labels intact when displaying the diagnostic view |
| 12-12 22:08:27 | seiiimy | [PR #4](https://github.com/seiiimy/brawl-online-wii/pull/4) | [527e9e61](https://github.com/seiiimy/brawl-online-wii/commit/527e9e619d65e2569a03a63cc8daf54c24dcdcb2) Add Wii Check pre-launch diagnostics, split media checks and download progress |
| 12-12 22:07:11 | Hero88go | Compartida | [423e443d](https://github.com/seiiimy/brawl-online-wii/commit/423e443de52088de5880a11da3b92d7528e9a0e9) Verify GitHub publisher identity and document the shared push and Wii steps |
| 12-12 22:06:05 | Hero88go | Compartida | [7f2bc791](https://github.com/seiiimy/brawl-online-wii/commit/7f2bc791d7c80082b07809c66ebe40672e365211) Report nonsecret workflow provenance for release verification |
| 12-12 22:05:24 | Hero88go | Compartida | [43261a3b](https://github.com/seiiimy/brawl-online-wii/commit/43261a3b4a8d53d40029f24faf6c3bb0623a381b) Publish Wii Check on shared pushes with no local compiler or key and show three steps |
| 12-12 22:03:22 | Hero88go | Compartida | [cc6f1fc7](https://github.com/seiiimy/brawl-online-wii/commit/cc6f1fc742304dbdc8735a225a1dbc6ffbe43eca) Enable hosted checker signing after Seimy's root-signed Check 11 migration |
| 12-12 22:02:13 | Hero88go | Compartida | [f9f742c6](https://github.com/seiiimy/brawl-online-wii/commit/f9f742c6ff66d0af84cc90391e248b4eb57cbc85) Merge pull request #3 from seiiimy/fix/wii-update-status-usb |
| 12-12 21:58:49 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [05c5cbfc](https://github.com/seiiimy/brawl-online-wii/commit/05c5cbfc4c9404a617a4b74bc193e0f9062c7678) Pin the reviewed Wii Check source and include isolated repair test steps for Hero |
| 12-12 21:56:35 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [8a72de4f](https://github.com/seiiimy/brawl-online-wii/commit/8a72de4f844a4ee34f2a3e15314e08c685fa9a75) Harden Wii Check self-update staging and rollback with fault injection tests |
| 12-12 21:52:19 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [41938153](https://github.com/seiiimy/brawl-online-wii/commit/419381531b3219d3c2290fe011687baf4f260d57) Document Wii recovery scenarios and hardware release checks for Hero |
| 12-12 21:51:43 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [c592df40](https://github.com/seiiimy/brawl-online-wii/commit/c592df401dc31ca35b19ee3019ae5818a101e809) Validate plugin rollback, surface launcher recovery and recheck SD space before each block |
| 12-12 21:45:56 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [88868281](https://github.com/seiiimy/brawl-online-wii/commit/88868281a3b8863221fa920ba86ee2b884fcbc86) Give Hero the PR #3 USB diagnosis, release checklist and verification steps |
| 12-12 21:42:46 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [1d56257a](https://github.com/seiiimy/brawl-online-wii/commit/1d56257ac62576d4cefe42e40715d5e8cad9163a) Document USB Play diagnosis, evidence limits and physical test matrix |
| 12-12 21:42:43 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [faf7824c](https://github.com/seiiimy/brawl-online-wii/commit/faf7824ce43d2ab9b16aa921ce9d1c966040e7ad) Verify controller input, retry, consent and blocked actions on host |
| 12-12 21:42:41 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [335209b2](https://github.com/seiiimy/brawl-online-wii/commit/335209b2a53902adbe8e5efc13ff1870e3164936) Add valid and unrecognized USB directory fixtures |
| 12-12 21:42:37 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [6a2f914e](https://github.com/seiiimy/brawl-online-wii/commit/6a2f914e0fdc68b3f01c506958fc4616f4c78228) Test Auto name matching against header-only detection |
| 12-12 21:42:34 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [bfbb2dc2](https://github.com/seiiimy/brawl-online-wii/commit/bfbb2dc2c4a95ba79528b0a9ca20e15cae157116) Allow manual online rechecks and separate service status from verified local files |
| 12-12 21:42:27 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [e42235f7](https://github.com/seiiimy/brawl-online-wii/commit/e42235f72b249a74826af6356aca0c9c1a986f6b) Display available update controls and USB Auto hints |
| 12-12 21:42:21 | seiiimy | [PR #3](https://github.com/seiiimy/brawl-online-wii/pull/3) | [e2a6b011](https://github.com/seiiimy/brawl-online-wii/commit/e2a6b011204c6031e94267781d2c35487a83839e) Check Auto mode naming separately from Brawl media headers |
| 12-12 21:20:10 | Hero88go | Compartida | [1936a08e](https://github.com/seiiimy/brawl-online-wii/commit/1936a08e907659606c72e7547ef51b1e57f151a3) Test signed game helper downloads and native NKit startup on macOS |
| 12-12 21:18:09 | Hero88go | Compartida | [16899b9e](https://github.com/seiiimy/brawl-online-wii/commit/16899b9edc26c3abbb8eb0d1beac4a88a0f6e1ce) Add verified NKit conversion, compact split WBFS and signed game preparation updates |
| 12-12 21:06:09 | Hero88go | Compartida | [cd193dbc](https://github.com/seiiimy/brawl-online-wii/commit/cd193dbc13f5e21352258c1f27341a80d2373ea3) Run media preparation tests against the shipped Mac helper on macOS |
| 12-12 21:05:33 | Hero88go | Compartida | [80a3f967](https://github.com/seiiimy/brawl-online-wii/commit/80a3f96788ff2e6b0b88be6ae61c752d2a59caa9) Guard stock Project+ Update with reversible on-console repair and simplify Mac game preparation |
| 12-12 20:54:43 | Hero88go | Compartida | [2af2e805](https://github.com/seiiimy/brawl-online-wii/commit/2af2e805b4ec0883cee923989add36aa3b0586a1) Document existing-card recovery and separate Project+ from signed Wii updates |
| 12-12 20:53:05 | Hero88go | Compartida | [5a65a9af](https://github.com/seiiimy/brawl-online-wii/commit/5a65a9af1eb89391a2365a72dd4248c9fedf3027) Exercise the shipped preview 14 archive on macOS |
| 12-12 20:52:26 | Hero88go | Compartida | [62b6f1e5](https://github.com/seiiimy/brawl-online-wii/commit/62b6f1e51011e0cd382d75864669b66dad34448a) Recognize complete split US ISO sets in Wii Check 9 and clarify recovery from Project+ Update |
| 12-12 20:43:19 | Hero88go | Compartida | [6b7aac27](https://github.com/seiiimy/brawl-online-wii/commit/6b7aac27ff6b661d5a1ab31a1e4104318f77cdfc) Integrate Seimy recovery, add one-card SD test and lossless Mac ISO staging |
| 12-12 20:19:22 | seiiimy | Compartida | [311b75c3](https://github.com/seiiimy/brawl-online-wii/commit/311b75c3f3e5b5d7f578d603c08ad9846eba2570) Provide Hero with English recovery, hardware validation and release instructions |
| 12-12 20:18:15 | seiiimy | Compartida | [8138d179](https://github.com/seiiimy/brawl-online-wii/commit/8138d179666664512cc5138510eec036aea6b40c) Open the offline SD helper in English and retain the Spanish option |
| 12-12 20:13:52 | seiiimy | Compartida | [67e854f6](https://github.com/seiiimy/brawl-online-wii/commit/67e854f635bb870c4107b461122abd3917ba8386) Record failure handling, 38 simulated cut points and physical release gates |
| 12-12 20:13:49 | seiiimy | Compartida | [5bb73213](https://github.com/seiiimy/brawl-online-wii/commit/5bb732135bd97d66f7c0623f6cf57144091e7d2f) Document trusted checkpoint recovery and interruption matrix |
| 12-12 20:13:12 | seiiimy | Compartida | [e12b98cc](https://github.com/seiiimy/brawl-online-wii/commit/e12b98cc68d3650ee8522b8cce877fda520b8a69) Preserve a late custom file and refuse a swapped volume after read-back |
| 12-12 20:13:08 | seiiimy | Compartida | [35cf589c](https://github.com/seiiimy/brawl-online-wii/commit/35cf589c045f55fb840c286fafbc2e21b39983cb) Recheck media and destination at publication and before temporary cleanup |
| 12-12 20:12:41 | seiiimy | Compartida | [08cfd2eb](https://github.com/seiiimy/brawl-online-wii/commit/08cfd2eb6938b2a7b326fcebdb2c02b24c5a0581) Run all 38 network interruption cases in disposable directories |
| 12-12 20:12:38 | seiiimy | Compartida | [f6568812](https://github.com/seiiimy/brawl-online-wii/commit/f6568812a9f4e3d20fe39058c51250fb7ff74384) Exercise the actual repair logic with a Windows SHA-256 host harness |
| 12-12 20:12:31 | seiiimy | Compartida | [0bbd0bba](https://github.com/seiiimy/brawl-online-wii/commit/0bbd0bba446b67762b61518cc0ad30d87916b977) Test space failure, changed plan, altered partial, retry exhaustion and write errors |
| 12-12 20:12:01 | seiiimy | Compartida | [0e639d2a](https://github.com/seiiimy/brawl-online-wii/commit/0e639d2a91af629fda5995643adb8c7ad75652f2) Check free SD clusters and sync each verified block before continuing |
| 12-12 20:11:56 | seiiimy | Compartida | [f0e8351e](https://github.com/seiiimy/brawl-online-wii/commit/f0e8351e9470c6ba43c8b69e87b9e83de61e6f94) Verify partial checkpoints, constrain writes to approved files and bound retries |
| 12-12 20:11:47 | seiiimy | Compartida | [8189210a](https://github.com/seiiimy/brawl-online-wii/commit/8189210ad68926ef6eb5d9dbdc1b27823f540df3) Validate per-block hashes and exact catalog coverage on both editions |
| 12-12 20:11:43 | seiiimy | Compartida | [a9dc5971](https://github.com/seiiimy/brawl-online-wii/commit/a9dc597108d15428d0aaf8e8b8504960d36b597d) Pin all 38 uncompressed menu blocks for independent verification |
| 12-12 20:05:29 | seiiimy | Compartida | [873d3ee9](https://github.com/seiiimy/brawl-online-wii/commit/873d3ee9a23fdfdcc23a81c2b2a9d9a8fef607a8) Hand off extended recovery, both archive checks and hardware acceptance steps |
| 12-12 20:05:26 | seiiimy | Compartida | [61c81726](https://github.com/seiiimy/brawl-online-wii/commit/61c817265f941530ae3cd9757ff5631022192dd2) Describe optional scan and independent startup checks |
| 12-12 20:04:58 | seiiimy | Compartida | [5eaa9728](https://github.com/seiiimy/brawl-online-wii/commit/5eaa9728445dc8e5eb8d77dd72934ccdc55cb7c6) Check both catalogs and optionally verify full official Lite and Full archives offline |
| 12-12 20:04:20 | seiiimy | Compartida | [70dc29ec](https://github.com/seiiimy/brawl-online-wii/commit/70dc29ecb85f1ffac8201b9ffc15347ba72eea95) Check unordered, duplicated, missing and mismatched split files |
| 12-12 20:04:17 | seiiimy | Compartida | [5b3cea13](https://github.com/seiiimy/brawl-online-wii/commit/5b3cea1357982d2648d964515c48b900af3aa2db) Inspect all selected WBFS parts locally in English or Spanish |
| 12-12 20:04:12 | seiiimy | Compartida | [f8f86926](https://github.com/seiiimy/brawl-online-wii/commit/f8f869262b29a0a4a44d6ce5d0a1674ce506c208) Cover split WBFS gaps, cross-directory names and orphan media |
| 12-12 20:04:10 | seiiimy | Compartida | [5983c103](https://github.com/seiiimy/brawl-online-wii/commit/5983c1030ffcce0b168b9c5b7c21d1f922f4170c) Protect drives with orphaned or incomplete numbered WBFS parts |
| 12-12 20:03:45 | seiiimy | Compartida | [030e5832](https://github.com/seiiimy/brawl-online-wii/commit/030e5832c216f4dd3bfc2953d96ee8292c9a26dd) Add explicit 2/Y inspection and A/B confirmation for extra screens |
| 12-12 20:03:40 | seiiimy | Compartida | [5b6611c5](https://github.com/seiiimy/brawl-online-wii/commit/5b6611c5e2b32db8d435c6f4e90bdeb794b05403) Expose extra menu inspection in the verified screen |
| 12-12 20:03:37 | seiiimy | Compartida | [14bb12ff](https://github.com/seiiimy/brawl-online-wii/commit/14bb12ff057d2419b822c9b18c3bfdc0a704997f) Prove optional custom files cannot block core repairs |
| 12-12 20:03:33 | seiiimy | Compartida | [35342121](https://github.com/seiiimy/brawl-online-wii/commit/35342121a6877d6bb11ecf622630640c48004d25) Limit recovery to the selected group and report conflicts before writing |
| 12-12 20:03:29 | seiiimy | Compartida | [f404ca0d](https://github.com/seiiimy/brawl-online-wii/commit/f404ca0dbcda11daba5846b9ccdbb4d36e070e08) Pin 13 additional screens without changing the four-file startup gate |
| 12-12 20:03:24 | seiiimy | Compartida | [4f604d84](https://github.com/seiiimy/brawl-online-wii/commit/4f604d84011cf805d2f929dd98685c095bf184e3) Verify all 17 official menu entries in the archive test |
| 12-12 20:03:21 | seiiimy | Compartida | [58725486](https://github.com/seiiimy/brawl-online-wii/commit/587254865ef5e2a78c4c0365942834496babb929) Append verified Lite and Full shared HUD and menu ranges |
| 12-12 19:58:47 | seiiimy | Compartida | [7a08e7dd](https://github.com/seiiimy/brawl-online-wii/commit/7a08e7dd389ccc7ba7ea8a9f7e4efe9196253442) Document Hero release checks, physical validation matrix and safe handoff |
| 12-12 19:57:43 | seiiimy | Compartida | [b750b2e1](https://github.com/seiiimy/brawl-online-wii/commit/b750b2e15893d5034c96f91d99a9ffecc3d596a8) Cover installer drift, version reuse, signature errors and changed game assets |
| 12-12 19:57:40 | seiiimy | Compartida | [4e225ed1](https://github.com/seiiimy/brawl-online-wii/commit/4e225ed15dd1f1c6c76d45744aad31734ac315db) Validate signed release inputs and optionally compare live counters without deployment |
| 12-12 19:57:37 | seiiimy | Compartida | [a38d463c](https://github.com/seiiimy/brawl-online-wii/commit/a38d463c5c46d1ce15141c579e67006c86efdf7a) Exercise SD helper with synthetic media only |
| 12-12 19:57:35 | seiiimy | Compartida | [fbb598b3](https://github.com/seiiimy/brawl-online-wii/commit/fbb598b3d9f068312fae59520fefae05f7f3bae7) Check optional ISO and WBFS headers locally and explain FAT32 limit |
| 12-12 19:57:29 | seiiimy | Compartida | [2dc90dc4](https://github.com/seiiimy/brawl-online-wii/commit/2dc90dc4ee044f8dfcc716f621f05379dd87710d) Reuse one verified public resource per warm worker isolate |
| 12-12 19:57:25 | seiiimy | Compartida | [6a32a998](https://github.com/seiiimy/brawl-online-wii/commit/6a32a9982c4ff41521c137df9584137c6567aa42) Test late conflicts before the first write and require host assertions |
| 12-12 19:57:22 | seiiimy | Compartida | [b283a43f](https://github.com/seiiimy/brawl-online-wii/commit/b283a43f8528cc781e609fd07611dfd44548c120) Preflight all temporary destinations and parent folders before menu repair |
| 12-12 19:50:56 | seiiimy | Compartida | [0d0e5e07](https://github.com/seiiimy/brawl-online-wii/commit/0d0e5e07a6b83b6404e2ceb17a2b985e0a2ef714) Record experimental launch, menu repair and remaining hardware checks |
| 12-12 19:50:51 | seiiimy | Compartida | [c4ed5c15](https://github.com/seiiimy/brawl-online-wii/commit/c4ed5c158187b3f4e1ee881489a5ed7477298549) Provide a local archive verification test for release maintainers |
| 12-12 19:50:48 | seiiimy | Compartida | [d57c43c4](https://github.com/seiiimy/brawl-online-wii/commit/d57c43c4f61665cf567da9831a7c364260224ff2) Check authenticated framing and existing update and report paths offline |
| 12-12 19:49:31 | seiiimy | Compartida | [61962ae5](https://github.com/seiiimy/brawl-online-wii/commit/61962ae54109b5df23d14b38573627f5f5462d55) Offer explicit online menu recovery on compatible Wii installations |
| 12-12 19:49:26 | seiiimy | Compartida | [06ada60d](https://github.com/seiiimy/brawl-online-wii/commit/06ada60d0aa614694cf93380213b4475479cd5b8) Exercise interrupted downloads, stale temporary files and custom data |
| 12-12 19:49:23 | seiiimy | Compartida | [a25f8559](https://github.com/seiiimy/brawl-online-wii/commit/a25f855994a3c039de03cd9cec5c1e3b65fdaba9) Stage missing assets exclusively and verify before publishing |
| 12-12 19:49:19 | seiiimy | Compartida | [9a23e8f9](https://github.com/seiiimy/brawl-online-wii/commit/9a23e8f9f54ff5d708a956e1ee2e4db9b92bac65) Share pinned menu hashes and sizes between checker and repair |
| 12-12 19:49:16 | seiiimy | Compartida | [1641dfdf](https://github.com/seiiimy/brawl-online-wii/commit/1641dfdfc86ed9872e25558fd5480430e594795a) Handle authenticated fixed-index menu repair requests |
| 12-12 19:49:10 | seiiimy | Compartida | [b46116b5](https://github.com/seiiimy/brawl-online-wii/commit/b46116b58816a0061b20d071a17ea26b5a732f52) Limit repair fetches to four verified Project+ menu resources |
| 12-12 19:49:05 | seiiimy | Compartida | [f52fa5d5](https://github.com/seiiimy/brawl-online-wii/commit/f52fa5d54a3facd70a8cd85cbdd2af6108023f39) Generate a separate experimental HBC entry from the exact local 3.2.1 loader |
| 12-12 19:35:19 | seiiimy | Compartida | [7a467b50](https://github.com/seiiimy/brawl-online-wii/commit/7a467b50fb606b0cafb61c45ec6933f476286a08) Test repair retry, conflicts, incomplete restore and failure paths |
| 12-12 19:35:17 | seiiimy | Compartida | [26b4729a](https://github.com/seiiimy/brawl-online-wii/commit/26b4729a58220813774fef4b71b4368d57f9a4b1) Offer backed-up online missing-file repair without re-pairing |
| 12-12 19:35:11 | seiiimy | Compartida | [acef3140](https://github.com/seiiimy/brawl-online-wii/commit/acef314018502c3c235f5c8157265874313d4a94) Probe mounted SD and USB and query disc presence after update checks |
| 12-12 19:35:03 | seiiimy | Compartida | [f25eb580](https://github.com/seiiimy/brawl-online-wii/commit/f25eb580d0cd5c8d3d9cc6452e78071c4f5d1867) Show local source hints on the results screen |
| 12-12 19:35:00 | seiiimy | Compartida | [110d27d8](https://github.com/seiiimy/brawl-online-wii/commit/110d27d8cd56a793a700b910fcd922ff4692d93d) Exercise host scanner on synthetic fixtures |
| 12-12 19:34:57 | seiiimy | Compartida | [8f3d5927](https://github.com/seiiimy/brawl-online-wii/commit/8f3d5927ada468b6c1acf4b7c41b5f9fad8129de) Cover host image and scan edge cases |
| 12-12 19:34:52 | seiiimy | Compartida | [ebbcbd85](https://github.com/seiiimy/brawl-online-wii/commit/ebbcbd85a817c7a9ab4d67a5e3fee265878b6a8d) Scan mounted FAT volumes for Wii headers with bounded traversal |
| 12-12 19:28:52 | seiiimy | Compartida | [dd77e1ad](https://github.com/seiiimy/brawl-online-wii/commit/dd77e1adfe77ebacb33ccc76833e51a8a585bcc7) Distinguish a verified menu plugin from the required Brawl game source on Wii |
| 12-12 19:28:36 | seiiimy | Compartida | [0dec086d](https://github.com/seiiimy/brawl-online-wii/commit/0dec086d4d04b22d524bebbc88c195b3ef45d72d) Explain SD role, add read-only search and guard guided SD setup |
| 12-12 19:28:31 | seiiimy | Compartida | [75bcfda4](https://github.com/seiiimy/brawl-online-wii/commit/75bcfda49c3110d32b1cc3e7e88f7ab3157d5791) Cover renamed ISO, WBFS, mismatches and partial scans |
| 12-12 19:28:28 | seiiimy | Compartida | [edd0c0be](https://github.com/seiiimy/brawl-online-wii/commit/edd0c0beb24a0f05219a0a479cececd70e1390f4) Identify Brawl headers on removable drives without modifying media |
| 12-12 19:09:21 | Hero88go | Compartida | [a36c5dce](https://github.com/seiiimy/brawl-online-wii/commit/a36c5dcee29df2bb6a74d2f37bafcace91d7c7ca) Document Wii Check 7 upgrade, Wiimmfi diagnosis and Game 3 screenshots |
| 12-12 19:06:23 | Hero88go | Compartida | [7f1e3894](https://github.com/seiiimy/brawl-online-wii/commit/7f1e38945f5d8381e918d10ce9c09cc78602e563) Check Wii menu assets, guard Project+ music scene transitions and show companion rooms |
| 12-12 18:53:10 | Hero88go | Compartida | [30880ac6](https://github.com/seiiimy/brawl-online-wii/commit/30880ac6a59e3f607ff9e0510bb63f966ae96ede) Validate f42 mixed matches, add Wii chat input and guest fault records |
| 12-12 18:44:41 | Hero88go | Compartida | [05fdcd86](https://github.com/seiiimy/brawl-online-wii/commit/05fdcd869cb1946f6f05b344809a2bcbedd45e07) Verify shipped Mac staging package on macOS in an empty home |
| 12-12 18:17:29 | Hero88go | Compartida | [f194c216](https://github.com/seiiimy/brawl-online-wii/commit/f194c21696dac2e7ea87acdd65a3418aabd1034d) Add direct signed Wii updates, tester receipts, integrated recovery and Mac staging |
| 12-12 17:56:11 | Hero88go | Compartida | [7d1e0a41](https://github.com/seiiimy/brawl-online-wii/commit/7d1e0a4180ef36efde21b1da3713e42ffc378d95) Guide Wii setup in one window, preserve compatible cards and speed up verified backups |
| 12-12 17:36:27 | Hero88go | Compartida | [cb12d8ce](https://github.com/seiiimy/brawl-online-wii/commit/cb12d8ce13a6cb14cfd70a8719c460ca5488aa98) Hand off Wii setup, support, crossplay and chat to Seimy and Astra |
| 12-12 16:55:53 | Hero88go | Compartida | [f05aa8ab](https://github.com/seiiimy/brawl-online-wii/commit/f05aa8abd0f4f4e93737f92a0b1515f3a3bce144) Exercise the published game release through the live private feed |
| 12-12 16:53:23 | Hero88go | Compartida | [fa0bee52](https://github.com/seiiimy/brawl-online-wii/commit/fa0bee5220434843bd25a87a52d66f4d9c81b210) Deliver signed Project+ game and checker updates through the paired companion |
| 12-12 16:39:52 | Hero88go | Compartida | [340eda84](https://github.com/seiiimy/brawl-online-wii/commit/340eda8415c00f5c15f7b2e0ab1b1bec2eb8a721) Protect checker pairing, verify signed updates and exercise live Wii disc corrections |
