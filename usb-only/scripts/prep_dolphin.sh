#!/bin/bash
# Copy Brawl Online's Dolphin tree and fetch each submodule at its pinned commit.
set -e
SRC=/c/BrawlLab/native/dolphin
DST=/c/BrawlLab/usbonly/dolphin
if [ ! -f "$DST/CMakeLists.txt" ]; then cp -r "$SRC" "$DST"; fi
cd /c/BrawlLab/native
git ls-tree -r HEAD dolphin/Externals | grep commit | while read mode type sha path; do
  rel=${path#dolphin/}
  url=$(git config -f dolphin/.gitmodules --get-regexp '^submodule\..*\.path$' | awk -v p="$rel" '$2==p{print $1}' | sed 's/\.path$/.url/' | xargs -I{} git config -f dolphin/.gitmodules --get {})
  d="$DST/$rel"
  if [ -e "$d/.fetched" ]; then continue; fi
  echo "== $rel $sha $url"
  rm -rf "$d"; mkdir -p "$d"
  ( cd "$d" && git init -q && git remote add origin "$url" && git fetch -q --depth 1 origin "$sha" && git checkout -q FETCH_HEAD && touch .fetched ) || echo "FAILED $rel"
done
echo PREP_DONE
