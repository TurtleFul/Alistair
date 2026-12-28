#!/usr/bin/env bash
# Clean uninstaller for Alistair KDE Plasma 6 Theme.
# Usage: ./uninstall.sh [--local|--system]
set -euo pipefail

MODE="local"
for arg in "$@"; do
  case "$arg" in
    --local) MODE="local" ;;
    --system) MODE="system" ;;
    -h|--help)
      echo "Usage: $0 [--local|--system]"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

if [[ "$MODE" == "system" ]]; then
  SHARE_DIR="/usr/share"
  if [[ "$EUID" -ne 0 ]]; then
    echo "System uninstall requires root privileges. Re-run with sudo." >&2
    exit 1
  fi
else
  SHARE_DIR="${XDG_DATA_HOME:-$HOME/.local/share}"
fi

echo "== Removing Alistair KDE Plasma 6 Theme ($SHARE_DIR) =="

rm -f \
  "$SHARE_DIR/color-schemes/AlistairGraphite.colors" \
  "$SHARE_DIR/color-schemes/AlistairMoss.colors" \
  "$SHARE_DIR/konsole/AlistairGraphite.colorscheme" \
  "$SHARE_DIR/konsole/AlistairMoss.colorscheme" \
  "$SHARE_DIR/konsole/AlistairGraphite.profile" \
  "$SHARE_DIR/konsole/AlistairMoss.profile" \
  "$SHARE_DIR/org.kde.syntax-highlighting/themes/AlistairGraphite.theme" \
  "$SHARE_DIR/org.kde.syntax-highlighting/themes/AlistairMoss.theme" \
  "$SHARE_DIR/icons/hicolor/scalable/apps/alistair-start.svg" \
  "$SHARE_DIR/icons/hicolor/scalable/apps/alistair-start-graphite.svg" \
  "$SHARE_DIR/icons/hicolor/scalable/apps/alistair-start-moss.svg"

rm -rf \
  "$SHARE_DIR/plasma/desktoptheme/alistair" \
  "$SHARE_DIR/plasma/look-and-feel/org.alistair.graphite" \
  "$SHARE_DIR/plasma/look-and-feel/org.alistair.moss" \
  "$SHARE_DIR/aurorae/themes/alistair-graphite" \
  "$SHARE_DIR/aurorae/themes/alistair-moss" \
  "$SHARE_DIR/wallpapers/AlistairGraphite" \
  "$SHARE_DIR/wallpapers/AlistairMoss" \
  "$SHARE_DIR/yakuake/skins/alistair-graphite" \
  "$SHARE_DIR/yakuake/skins/alistair-moss" \
  "$SHARE_DIR/icons/Alistair-Graphite" \
  "$SHARE_DIR/icons/Alistair-Moss"

if [[ "$MODE" == "system" ]]; then
  rm -rf /usr/share/sddm/themes/alistair-graphite /usr/share/sddm/themes/alistair-moss
fi

if [[ "$MODE" == "local" ]]; then
  rm -f \
    "$HOME/.config/ghostty/themes/alistair-graphite" \
    "$HOME/.config/ghostty/themes/alistair-moss" \
    "$HOME/.config/kitty/themes/alistair-graphite.conf" \
    "$HOME/.config/kitty/themes/alistair-moss.conf" \
    "$HOME/.config/alacritty/themes/alistair-graphite.toml" \
    "$HOME/.config/alacritty/themes/alistair-moss.toml" \
    "$HOME/.config/tmux/themes/alistair-graphite.conf" \
    "$HOME/.config/tmux/themes/alistair-moss.conf"
  for css in "$HOME/.config/gtk-3.0/gtk.css" "$HOME/.config/gtk-4.0/gtk.css"; do
    if [[ -f "$css" ]] && grep -q "Alistair GTK" "$css" 2>/dev/null; then
      rm -f "$css"
    fi
  done
fi

echo "✓ Alistair removed cleanly. Switch back to Breeze Dark in System Settings if needed."
