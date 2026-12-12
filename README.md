# Brawl Online para Wii

Prototipo experimental de Project+ para Wii. Todavía no permite jugar en línea.

El parche `wii-native.patch` contiene los cambios de compilación, el codificador de mensajes JSON para hello, Direct y Unranked y el transporte UDP experimental con sus pruebas en Windows. La carpeta `game-code` incluye los archivos modificados para revisarlos por separado.

## Aplicar sobre el código original

Desde la raíz de este repositorio, con Git y un shell POSIX, ejecuta

```sh
git clone https://github.com/sarahkittyy/brawlonline.net.git upstream
cd upstream
git switch -c wii-native 8a80bbbc37117056c940709a917b05b4c3c7bb7d
git submodule update --init --recursive game-code/lib/BrawlHeaders
git apply --check ../wii-native.patch
git apply ../wii-native.patch
python tools/gamecode/setup_toolchain.py
WII_NATIVE=1 sh game-code/build.sh
```

Se requiere GNU Make. Para probar el codificador en Windows, ejecuta `python tests/test_wii_mm.py` desde `upstream/game-code/PPOnline`.

El REL experimental aún usa el cargador de escritorio. No lo instales en la consola. Faltan ENet, la integración con el juego, el rollback y las pruebas de sincronización contra PC.

## Transporte y conexión

Referencia de Melee en [yg-ranked](https://github.com/seiiimy/melee-wii-yougame/tree/682b5daf33576e7acc8e559a7184ef2038388048/wii/src/slippi). En so_mmws.h Slippi busca por WebSocket. En so_ygws.h YouGame maneja sesión, sala y candidatos. so_client.c coordina el paso a netplay. so_socket.h documenta las demoras de IOS y el uso de un único hilo para Wi-Fi.

Brawl Online usa ENet para la búsqueda. No se envían credenciales de Melee ni mensajes de sus proveedores. El adaptador nuevo se limita a IPv4 y a un destino a la vez. No hay inicio automático ni una opción jugable en el menú.

1. Cuando la red del juego esté disponible, iniciar startUdp desde el controlador de sesión. Consultar state hasta Searching o Failed.
2. Un solo productor envía datagramas con send. El mismo controlador lee con receive y devuelve cada paquete con release. Hay cuatro espacios de 1472 bytes por sentido. Al llenarse la cola de envío, send devuelve false. Solo el hilo de red llama a DWC.
3. Tras validar el rival y completar el intercambio con el servidor, usar handoff. Switching drena los envíos al servidor. Playing permite enviar al rival por el mismo socket. El filtro de origen no sustituye la autenticación del par.
4. Llamar a stopUdp fuera del bucle de fotogramas antes de descargar el REL. Esperar el cierre antes de volver a iniciar.

Desde game-code/PPOnline, ejecutar también `python tests/test_wii_udp.py`. La prueba usa el código C++ de las colas con sockets locales de Windows. No ejecuta el hilo de Wii ni comprueba DWC, NAT, la asignación de memoria de la consola, el servidor de pruebas o la sincronización de partidas.
