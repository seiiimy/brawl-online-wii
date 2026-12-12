# Brawl Online para Wii

Prototipo experimental de Project+ para Wii. Todavía no permite jugar en línea.

El parche `wii-native.patch` contiene los cambios de compilación, el codificador de mensajes JSON para hello, Direct y Unranked y sus pruebas en Windows. La carpeta `game-code` incluye los archivos modificados para revisarlos por separado.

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

El REL experimental aún usa el cargador de escritorio. No lo instales en la consola. Faltan el transporte, la integración con el juego, el rollback y las pruebas de sincronización contra PC.
