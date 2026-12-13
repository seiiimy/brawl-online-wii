# Handoff para Hero y su agente · 13 de diciembre de 2026

**Prioridad.** Aislar la pantalla negra al pulsar Play en Project+ con Brawl en USB. El menú de Project+ sí abre. El jugador recuerda que funcionaba antes de Check 10. Falta identificar el primer cambio que falla. Registrar por separado el borde rojo al salir de Wii Check.

## Qué está publicado

| Referencia | Resultado |
| --- | --- |
| Rama compartida | `crossplay/input-session` |
| [Wii Check 16](https://github.com/seiiimy/brawl-online-wii/releases/tag/wii-321-g3-c16) | [PR #7](https://github.com/seiiimy/brawl-online-wii/pull/7) · [código publicado](https://github.com/seiiimy/brawl-online-wii/commit/a2e9038764149e1deb0b62d4e2afc0159c796ab2) |
| [Publish Wii](https://github.com/seiiimy/brawl-online-wii/actions/runs/49160598994) | El 13 de diciembre el publicador comparó los bytes servidos con el paquete generado y confirmó Game 3 sin cambios. |
| SHA-256 de checker.bwc | `c5928b3f18795ff0d1fe321be5f3f5fdb1cd5f7018fcd39c01c4eaed7e7dfccd` |

Check 16 incluye el menú en una columna, progreso y verificación de descargas, y actualización de icon.png y meta.xml al abrir el verificador y tras una actualización verificada. Conserva el icono anterior en bo-icon.bak cuando corresponde. La versión del instalador de PC se gestiona aparte. Companion 16 es otra entrega.

Para actualizar, abrir Homebrew Channel → Brawl Online Wii Check con conexión. Dejar SD y USB conectados. Si lo solicita, salir con HOME o START y volver a abrir hasta que indique la versión actual. Para repetir la consulta usar − o L. Comprobar la versión dentro de Wii Check y luego la ficha de Homebrew. Evitar Project+ Update para esta prueba.

## Qué sigue en revisión

El [PR #6](https://github.com/seiiimy/brawl-online-wii/pull/6) en `fix/wii-update-status-usb` conserva el trabajo experimental. Consultar la [guía técnica](https://github.com/seiiimy/brawl-online-wii/blob/fix/wii-update-status-usb/HERO-REVIEW.md) y el [diseño de informes](https://github.com/seiiimy/brawl-online-wii/blob/fix/wii-update-status-usb/launcher-ui/PLAY-TRACE.md). Mantenerlo como borrador. No volver a publicar el menú por separado.

- Check 16 no instala un launcher nuevo, el botón de prueba USB ni los informes de Play. El candidato de Play se genera aparte. El publicador tampoco despliega el worker ni el instalador de PC.
- En simulación se reprodujeron un cierre duplicado de WPAD, un salto al cargador tras fallar la recarga de IOS y la aceptación de un cargador truncado. El diagnóstico podía clasificar una lectura parcial como correcta. Falta demostrar si alguno explica el bloqueo físico.
- La selección regional puede preferir otro GCT a RSBE01 si hay varios. Registrar la región real y el ID seleccionado sin borrar archivos.
- El envío de etapas requiere consentimiento separado. Revisar el receptor por separado, sin subir archivos de depuración completos, rutas o identificadores. Conservar el funcionamiento sin conexión.

## Orden de revisión

1. Leer [AGENTS.md](AGENTS.md). Revisar estado local, conservar cambios y actualizar referencias de origin. Comparar el borrador con la rama compartida. Seguir [USB-PLAY-CHECK.md](USB-PLAY-CHECK.md) y los comandos de la guía técnica.
2. Confirmar en TV el menú, ambos mandos, porcentaje, reinicio, versión e icono de Homebrew. Los ensayos en PC cubrieron navegación, actualización, reversión y 18 casos de descarga, incluidos 12 rechazos esperados.
3. Probar el arranque directo desde Homebrew y después de cerrar Wii Check. Usar una copia de prueba, el mismo puerto, unidad y mando. Comparar USB y Auto por separado. Registrar versión y hashes del launcher y loader antes de cambiar nada.
4. Comparar el launcher protegido y el candidato con el mismo menú. En cada menú se ejecutaron 28 casos de referencia y 34 del candidato. El salto final se simuló. Solo una prueba física puede confirmar que se llega a jugar en la consola afectada.
5. Dejar resultados en el PR y separar cualquier cambio de arranque, receptor o instalador antes de decidir su publicación. Sin cambios a Game 3, SDK, firma ni workflows.

| Build y hashes | Directo o tras Check | Método y región | Última etapa | ¿Llegó al juego? | Salida y reintento |
| --- | --- | --- | --- | --- | --- |
| Pendiente de Wii física | | | | | |

[Archivo de pruebas de recuperación del PR #2](HERO-HANDOFF-PR2.md). El procedimiento de firma local que aparece allí quedó obsoleto.
