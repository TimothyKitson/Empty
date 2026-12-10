#!/bin/bash
set -e
src="$(cd "$(dirname "$0")/.." && pwd)"
out="$(mkdir -p "${1:-dist}" && cd "${1:-dist}" && pwd)"
stage="$(mktemp -d)"
root="$stage/OmarchyBuddy"
mkdir -p "$root/app"
cp "$src"/omarchy_buddy.py "$src"/claude_buddy_dad.pyw "$src"/dadsys.py "$src"/buddy_extras.py "$src"/buddy_art.py "$src"/buddy_race.py "$src"/buddy_wl.py "$src"/icon.png "$root/app/"
mkdir -p "$root/app/voice"
cp "$src"/voice/* "$root/app/voice/" 2>/dev/null || true
cp "$src"/omarchy/install.sh "$src"/omarchy/uninstall.sh "$src"/omarchy/README.txt "$root/"
chmod +x "$root/install.sh" "$root/uninstall.sh"
tar -C "$stage" -czf "$out/OmarchyBuddy.tar.gz" OmarchyBuddy
rm -rf "$stage"
echo "$out/OmarchyBuddy.tar.gz"
