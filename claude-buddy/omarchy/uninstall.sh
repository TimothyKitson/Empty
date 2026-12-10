#!/bin/bash
pkill -f "omarchy-buddy/omarchy_buddy.py" 2>/dev/null || true
cfg="${XDG_CONFIG_HOME:-$HOME/.config}"
rm -rf "$HOME/.local/share/omarchy-buddy"
rm -f "$HOME/.local/bin/omarchy-buddy" "$HOME/.local/share/applications/omarchy-buddy.desktop" "$cfg/autostart/omarchy-buddy.desktop"
if [ -f "$cfg/hypr/autostart.conf" ]; then
  sed -i '/omarchy-buddy --startup/d' "$cfg/hypr/autostart.conf"
fi
echo "Omarchy Buddy removed. His settings are still in $cfg/omarchy-buddy and his art in ~/Documents/cBuddy."
