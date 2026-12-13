#!/bin/bash
# Mac helper. Prepare a new private staging folder only. Never write to /Volumes.
set -euo pipefail
cd "$(dirname "$0")"
export COPYFILE_DISABLE=1
work="$(mktemp -d "$HOME/BrawlWii.XXXXXXXX")"
base="Project+ v3.2.1 (Wii Lite)"
printf 'Preparing a folder on your Mac. Leave your existing cards unplugged.\n'
printf 'Downloading the official 1.56 GB Project+ Wii Lite archive...\n'
/usr/bin/curl --fail --location --proto '=https' --proto-redir '=https' --retry 2 --output "$work/Lite.zip" 'https://github.com/Project-Plus-Development-Team/PPlusReleases/releases/download/v3.2.1/Project+.v3.2.1.Wii.Lite.zip'
verify() {
    actual="$(/usr/bin/shasum -a 256 "$1" | /usr/bin/awk '{print $1}')"
    if [ "$actual" != "$2" ]; then echo "Verification failed. Do not copy files."; exit 1; fi
}
verify "$work/Lite.zip" 1691cc998b1244604e9ff3b0d82ac07111d6e388ffcc618e58d788b7be5012df
verify "SD/apps/brawl-wii-check/boot.dol" 96697299af869928f5a4f3ccf39f6cd64aca715d642f5e28910c8b1ef891668e
/usr/bin/unzip -q "$work/Lite.zip" "$base/apps/*" "$base/Project+/*" -d "$work"
verify "$work/$base/apps/project+/boot.dol" ccf42b99dc2d25b7b18886c3843441c4a8fed227244cc0e2860ccdd0874d4e08
verify "$work/$base/Project+/RSBE01.GCT" bd3ecff31f6e44e94d191dd8d6e4ea8c15736234f038872b60bdf7c81dbfe525
test -f "$work/$base/apps/project+/loader.dol"
test ! -e "$work/$base/apps/brawl-wii-check"
/bin/cp -R SD/apps/brawl-wii-check "$work/$base/apps/"
echo "Back up your existing SD. Copy only missing folders per START HERE. Never replace apps or Project+."
/usr/bin/open "$work/$base"
