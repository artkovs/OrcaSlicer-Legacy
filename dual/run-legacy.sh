#!/bin/bash
# Called with an isolated job directory and a full current-project snapshot.
set -eu
engine=$1
job=$2
plate=$3
destination=$4
templates=$5
if [[ -d "$engine/Contents" ]]; then
  executable=$(/usr/libexec/PlistBuddy -c "Print CFBundleExecutable" "$engine/Contents/Info.plist")
  engine="$engine/Contents/MacOS/$executable"
fi
cd "$job"
exec >"$job/engine.log" 2>&1
case "$plate" in ''|*[!0-9]*|0) exit 2;; esac
args=(--allow-newer-file --slice "$plate" --outputdir "$job")
if [[ -n "$templates" ]]; then
  for key in machine_start_gcode machine_end_gcode change_filament_gcode layer_change_gcode time_lapse_gcode; do
    value=$(cat "$templates/$key.txt")
    args+=("--${key//_/-}" "$value")
  done
fi
"$engine" "${args[@]}" "$job/project.3mf"
result="$job/plate_$plate.gcode"
test -s "$result"
head -c 2048 "$result" | grep -q 'OrcaSlicer 2.4.2'
# Publish on the destination filesystem, including for network/removable volumes.
tmp=$(mktemp "$(dirname "$destination")/.orca-legacy.XXXXXXXX")
trap 'rm -f "$tmp"' EXIT
cp "$result" "$tmp"
mv -f "$tmp" "$destination"
