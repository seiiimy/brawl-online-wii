#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
echo "Choose your US Brawl ISO, RVZ or WBFS. This makes a new copy in your home folder."
iso=$(/usr/bin/osascript -e 'POSIX path of (choose file with prompt "Choose your US Brawl ISO, RVZ or WBFS on this Mac")')
if ! command -v python3 >/dev/null || ! python3 -c 'import sys;sys.exit(sys.version_info < (3,8))'; then
  echo "Python 3.8 or newer is required. Nothing was copied."
  exit 1
fi
result="$(mktemp -d "$HOME/Brawl-Output.XXXXXXXX")"
python3 brawl_sd.py "$iso" --output "$result"
echo "Back up the card. Copy RSBE01 into wbfs only if it does not already exist."
echo "Keep all parts together. Never replace existing files."
/usr/bin/open "$result"/Brawl-SD-*/wbfs
