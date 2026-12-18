# Integración GekkoNet 1v1

Esta rama se ocupa del protocolo de entradas confirmadas, la integración con Lobby y la preparación del bloque PPOM para la carga. Integra las sugerencias de `crossplay/input-session`. Los paquetes S solo alimentan el callback de sugerencias. Los paquetes G transportan las entradas confirmadas.

## Interfaz

- El hilo de juego controla Link. El hilo del mando publica el límite de entradas anticipadas mediante queuedEarly cuando el paquete entra en la cola. El trabajador UDP intercambia paquetes por las colas.
- El cliente de Sarahkittyy puede confirmar un paquete antes de que submit registre esa entrada. Un ACK acumulativo puede avanzar hasta el final del historial enviado. Si adelanta uno o dos fotogramas se exige que ya estén en la cola anticipada. Nunca se descarta una entrada futura ni se acepta un avance mayor.
- Cada entrada son los 64 bytes de gfPadStatus de un jugador, en el orden de bytes de la memoria del juego. Los índices empiezan en cero.
- submit recibe un fotograma local por índice, en orden. consume devuelve false mientras falte una entrada confirmada. En ese caso el juego debe esperar sin avanzar la simulación.
- El cambio a combate sigue pendiente de los hooks del juego, las comprobaciones de carga y la sincronización. No publicar una versión para SD todavía.

## Prueba

Con el parche de esta rama aplicado sobre la revisión indicada en README y g++ con C++20 en PATH, ejecutar desde game-code/PPOnline:

```sh
python tests/test_wii_gekko.py
```

Se compila GekkoLib del árbol de Dolphin con registro de diagnóstico desactivado y sin ASIO. El adaptador de prueba conecta ambos extremos en memoria. No ejecuta Dolphin ni valida fotogramas de juego en Wii.

## Integración pendiente en el juego

Tras acordar la configuración de ambos jugadores, llamar a room.connectInputs con un identificador de sesión local de 16 bits distinto de cero y el reloj en milisegundos. Seguir llamando a room.step incluso mientras se espera una entrada. Comprobar link1v1.ready() en la barrera de inicio. Abandonar si la sala entra en Silent o Left.

stageSession requiere una copia de PPOM::Session ya inicializada para el primer juego, con dos jugadores en SS_LOBBY. Preparar los datos en una copia antes de publicarlos en el juego. Las pruebas usan datos sintéticos. Falta aplicar el estado de carga real, conectar la captura de mandos y verificar la simulación.
