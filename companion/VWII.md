# Wii U Wii Mode setup preview 1

Download **BrawlVWiiSetup.exe** only for Wii U. Separate Windows installer. This preview prepares the Project+ base on SD for an existing [vWii Homebrew Channel](https://wii.hacks.guide/vwii-homebrew-channel). It does not install online play or Wii Check. No physical Wii U test yet.

Use the SD root. Only the Project+ app and Project+ data are eligible for installation. No changes to Wii U homebrew, IOS, USB loader settings or private save folders. Disc and previously configured vWii USB game launch are test options. Do not use an original Wii system installer on Wii U.

SHA-256 `9409ce5a3f2a6287e19deda1a9d4bf99e5b8b4614915f5cdd22efb97d6276ac5`

## Protect your files

The Windows executable includes its runtime. No Python setup, admin install or drive formatting. Keep the PC plugged in and let verification finish. Choose a separate blank FAT32 SD for trials if you can.

1. Choose the primary SD root or a clean staging folder. Choose **Add USB or SD backup** for a second FAT32 volume. Only the primary receives files.
2. **Back up before writes** starts on. The app checks both selected drives and finishes both PC copies before any installation. A read error, full disk or changed volume stops setup. To skip, untick the box and confirm explicitly. Use **Back up** to take a copy without installing.
3. Keep the entire `%LOCALAPPDATA%/BrawlWii/Backups` folder private. It contains unencrypted local data, including any pairing files. Each timestamped .bws list refers to the shared files directory. Identical content is stored once. Allow PC space for the unique contents of both cards. This can take minutes or longer on slow readers.
4. **Restore** to an empty FAT32 drive or empty staging folder. Choose the .bws for the desired drive and date. Restoration verifies hashes and refuses to replace differing files. Reuse an empty card to return to an earlier version without deleting newer data. A restore to a populated card only adds missing files.

File backups cover accessible folders and files on the selected volumes, including custom stages. Windows recycling and volume metadata are excluded. This does not back up NAND, console saves outside the selected files, partition tables or Wii U formatted storage. Never format a console drive at a Windows prompt.

## En espa?ol

Elige la SD principal. Para proteger tambi?n un USB FAT32, pulsa **Add USB or SD backup** y selecci?nalo. Deja activado **Back up before writes**. Usa **Back up** para guardar sin instalar. Para recuperar una versi?n anterior, elige una SD vac?a, pulsa **Restore** y selecciona el archivo .bws por fecha y unidad. Conserva la carpeta Backups completa y privada. Nunca formatees una unidad de la consola desde Windows.
