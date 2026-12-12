# Integración GekkoNet 1v1

Esta rama se ocupa del protocolo de entradas confirmadas, la integración con Lobby y la preparación del bloque PPOM para la carga. Para trabajar en paralelo, se propone desarrollar en otra rama el cargador de Wii, la inicialización de red y el menú. Comentar en la PR si ya hay cambios que se solapan.

## Interfaz

- Un único hilo de juego llama a Link. El trabajador UDP solo intercambia paquetes por las colas.
- Cada entrada son los 64 bytes de gfPadStatus de un jugador, en el orden de bytes de la memoria del juego. Los índices empiezan en cero.
- submit recibe un fotograma local por índice, en orden. consume devuelve false mientras falte una entrada confirmada. En ese caso el juego debe esperar sin avanzar la simulación.
- El cambio a combate sigue pendiente de los hooks del juego, las comprobaciones de carga y la sincronización. No publicar una versión para SD todavía.

## Prueba

Con el parche de esta rama aplicado sobre la revisión indicada en README y g++ con C++20 en PATH, ejecutar desde game-code/PPOnline:

```sh
python tests/test_wii_gekko.py
```

Se compila GekkoLib del árbol de Dolphin con registro de diagnóstico desactivado y sin ASIO. El adaptador de prueba conecta ambos extremos en memoria. No ejecuta Dolphin ni valida fotogramas de juego en Wii.
