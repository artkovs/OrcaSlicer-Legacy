#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
test "$(uname -m)" = arm64
src="$root/upstream"
app="$src/build/arm64/OrcaSlicer/OrcaSlicer.app"
cd "$src"
test "$(git rev-parse HEAD)" = 40c05129f566f3aef354ef4f9a6b3761fc678365
git apply "$root/legacy-fuzzy-skin.patch"
./build_release_macos.sh -sx -a arm64 -j 3
exe="$(/usr/libexec/PlistBuddy -c 'Print CFBundleExecutable' "$app/Contents/Info.plist")"
lipo -verify_arch arm64 "$app/Contents/MacOS/$exe"
while IFS= read -r -d '' f; do
  if file -b "$f" | grep -q 'Mach-O'; then codesign --force --sign - "$f"; fi
done < <(find "$app" -type f -print0)
codesign --force --deep --sign - "$app"
codesign --verify --deep --strict "$app"
python3 "$root/tests/coupon.py"
python3 "$root/tests/test_app.py" "$app/Contents/MacOS/$exe"
stage="$(mktemp -d)"
ditto "$app" "$stage/OrcaSlicer Legacy.app"
ln -s /Applications "$stage/Applications"
hdiutil create -volname 'OrcaSlicer Legacy 2.5.3' -srcfolder "$stage" -format UDZO "$root/OrcaSlicer-Legacy-2.5.3-arm64.dmg"
hdiutil verify "$root/OrcaSlicer-Legacy-2.5.3-arm64.dmg"
