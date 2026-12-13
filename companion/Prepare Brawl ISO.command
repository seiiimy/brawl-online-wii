#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
echo "Brawl Online Wii   /   Compact game setup"
echo "Choose US Brawl. Allow 10 GB free on this Mac."
echo "The signed helper checks for updates and downloads the verified NKit converter once."
echo "Your game stays on this Mac. No SD files change."
if ! command -v python3 >/dev/null || ! python3 -c 'import sys;sys.exit(sys.version_info < (3,8))'; then
  echo "Install Python 3.8 or newer from python.org and reopen this file."
  exit 1
fi
iso=$(/usr/bin/osascript -e 'POSIX path of (choose file with prompt "Choose US Brawl - NKit, ISO, RVZ or WBFS")')
python3 prep_app.py "$iso" "$HOME"
