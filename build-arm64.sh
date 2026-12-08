#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
test "$(uname -m)" = arm64
app="$root/OrcaSlicer.app"
exe="$(/usr/libexec/PlistBuddy -c 'Print CFBundleExecutable' "$app/Contents/Info.plist")"
lipo "$app/Contents/MacOS/$exe" -verify_arch arm64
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
