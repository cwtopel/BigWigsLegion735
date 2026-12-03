#!/usr/bin/env bash
# Build the release archive for BigWigs-Legion-735 from this checkout.
#
# WoW needs the addon folders themselves at Interface/AddOns/, so the archive
# carries BigWigs*, nothing else (no tools/, no README, no .git).  Bytes are
# copied verbatim - the tree is CRLF and WoW's TOC parser is picky.
set -euo pipefail

cd "$(dirname "$0")/.."

ver=$(sed -n 's/^## Version:[[:space:]]*//p' BigWigs/BigWigs.toc | tr -d '\r')
name=${1:-"BigWigs-Legion-${ver}"}
out="/tmp/${name}.zip"

folders=$(find . -maxdepth 1 -type d -name 'BigWigs*' -printf '%f\n' | sort)

# sanity: every content pack must declare its TOC, and nothing may be uncommitted
for f in $folders; do
    ls "$f"/*.toc >/dev/null 2>&1 || { echo "missing .toc in $f"; exit 1; }
done
if [ -n "$(git status --porcelain)" ]; then
    echo "working tree is dirty - commit or stash before packaging" >&2
    exit 1
fi

rm -f "$out"
zip -q -r -X "$out" $folders
echo "$folders" | tr '\n' ' '; echo "-> $out ($(du -h "$out" | cut -f1))"
echo
echo "contents:"; unzip -l "$out" | sed -n '1,12p'
