#!/bin/bash
set -euo pipefail
app="$PWD/OrcaSlicer.app"
out="$app/Contents/Resources/DualEngine"
old="$app/Contents/Helpers/Legacy.app"
dmg=OrcaSlicer-Dual-2.5.3-2.4.2-arm64.dmg
mount=$(mktemp -d)
curl -fL --retry 3 https://github.com/OrcaSlicer/OrcaSlicer/releases/download/v2.4.2/OrcaSlicer_Mac_universal_V2.4.2.dmg -o "$RUNNER_TEMP/old.dmg"
echo "e15e7bb1b66214ec6e96b169b388004179c4f5f705effcdaf8c80d4992ee0366  $RUNNER_TEMP/old.dmg" | shasum -a 256 -c -
hdiutil attach -nobrowse -readonly -mountpoint "$mount" "$RUNNER_TEMP/old.dmg"
trap 'hdiutil detach "$mount"' EXIT
source_app=$(find "$mount" -maxdepth 1 -name '*.app' -print -quit)
mkdir -p "$out" "$app/Contents/Helpers"
ditto "$source_app" "$old"
exe() { /usr/libexec/PlistBuddy -c 'Print CFBundleExecutable' "$1/Contents/Info.plist"; }
modern="$app/Contents/MacOS/$(exe "$app")"
legacy="$old/Contents/MacOS/$(exe "$old")"
lipo "$modern" -verify_arch arm64
lipo "$legacy" -verify_arch arm64
cmp "$legacy" "$source_app/Contents/MacOS/$(exe "$source_app")"
cp dual/run-legacy.sh "$out/"
python3 dual/templates.py "$old/Contents/Resources/profiles/BBL/machine" "$out"
# Sign inside out. Preserve the upstream copy of the bundled engine.
while IFS= read -r -d '' f; do
  if file -b "$f" | grep -q 'Mach-O'; then codesign --force --sign - "$f"; fi
done < <(find "$app" -path "$old" -prune -o -type f -print0)
codesign --verify --deep --strict "$old" || codesign --force --deep --sign - "$old"
codesign --force --sign - "$app"
codesign --verify --deep --strict "$app"
python3 tests/shell_coupon.py
python3 dual/test.py "$modern" "$legacy" "$out/run-legacy.sh"
stage=$(mktemp -d)
ditto "$app" "$stage/OrcaSlicer Dual.app"
ln -s /Applications "$stage/Applications"
hdiutil create -volname 'OrcaSlicer Dual' -srcfolder "$stage" -format UDZO "$dmg"
hdiutil verify "$dmg"
shasum -a 256 "$dmg" > SHA256SUMS.txt
