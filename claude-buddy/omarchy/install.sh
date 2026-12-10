#!/bin/bash
set -e
here="$(cd "$(dirname "$0")" && pwd)"
dest="$HOME/.local/share/omarchy-buddy"
bin="$HOME/.local/bin/omarchy-buddy"
apps="$HOME/.local/share/applications"
need=(python python-gobject python-cairo gtk3 gtk-layer-shell tk python-pillow mpv libpulse)
if command -v pacman >/dev/null 2>&1; then
  missing=()
  for p in "${need[@]}"; do
    pacman -Qi "$p" >/dev/null 2>&1 || missing+=("$p")
  done
  if [ ${#missing[@]} -gt 0 ]; then
    echo "Installing what Omarchy Buddy needs: ${missing[*]}"
    sudo pacman -S --needed --noconfirm "${missing[@]}"
  fi
else
  echo "This doesn't look like Arch or Omarchy."
  echo "Install these yourself first: Python 3, PyGObject (GTK 3), pycairo, gtk-layer-shell, Tk, Pillow and mpv."
fi
pkill -f "omarchy-buddy/omarchy_buddy.py" 2>/dev/null || true
rm -rf "$dest"
mkdir -p "$dest" "$HOME/.local/bin" "$apps"
cp -r "$here/app/." "$dest/"
cat > "$bin" <<LAUNCH
#!/bin/bash
exec python3 "$dest/omarchy_buddy.py" "\$@"
LAUNCH
chmod +x "$bin"
cat > "$apps/omarchy-buddy.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Omarchy Buddy
Comment=Claude, your little desktop buddy
Exec=$bin
Icon=$dest/icon.png
Terminal=false
Categories=Utility;
DESK
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$apps" >/dev/null 2>&1 || true
echo "Installed. Starting Omarchy Buddy."
if command -v uwsm >/dev/null 2>&1; then
  setsid -f uwsm app -- "$bin" >/dev/null 2>&1 || setsid -f "$bin" >/dev/null 2>&1
else
  setsid -f "$bin" >/dev/null 2>&1
fi
echo "You can also open it from the app launcher: Omarchy Buddy."
