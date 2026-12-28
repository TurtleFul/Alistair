#!/usr/bin/env bash
# Opens a standardized QA suite of KDE Plasma 6 surfaces, apps, popups, and OSDs
# for visual comparison against docs/preview/index.html and Figma Hero Mockups.
# Usage: ./vm/open-qa-apps.sh [--gtk] [--explorer]
set -euo pipefail

if [[ "$(uname -s)" != "Linux" ]]; then
  echo "This script runs INSIDE your Linux KDE Plasma 6 VM, not on macOS." >&2
  echo "See docs/DEV_SETUP.md to boot your Fedora KDE VM in UTM first." >&2
  exit 1
fi

OPEN_GTK=0
OPEN_EXPLORER=0

for arg in "$@"; do
  case "$arg" in
    --gtk) OPEN_GTK=1 ;;
    --explorer) OPEN_EXPLORER=1 ;;
    -h|--help)
      echo "Usage: $0 [--gtk] [--explorer]"
      echo "  --gtk       Also launch GTK4 / GTK3 widget factory for cross-toolkit QA"
      echo "  --explorer  Also launch plasmathemeexplorer for live 9-slice SVG inspection"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

launch() {
  local bin="$1"
  shift
  if command -v "$bin" >/dev/null 2>&1; then
    echo "-> Launching $bin $*"
    nohup "$bin" "$@" >/dev/null 2>&1 &
  else
    echo "  (skipped: $bin not installed)"
  fi
}

echo "== Alistair Visual QA Harness =="
launch systemsettings kcm_lookandfeel
sleep 0.4
launch dolphin "$HOME"
sleep 0.3
launch konsole

if [[ "$OPEN_EXPLORER" -eq 1 ]]; then
  launch plasmathemeexplorer
fi

if [[ "$OPEN_GTK" -eq 1 ]]; then
  if command -v gtk4-widget-factory >/dev/null 2>&1; then
    launch gtk4-widget-factory
  elif command -v gtk3-widget-factory >/dev/null 2>&1; then
    launch gtk3-widget-factory
  else
    echo "  (skipped: install gtk4-devel/gtk-4-examples for GTK widget factory)"
  fi
fi

# Fire a standardized Notification Toast
if command -v notify-send >/dev/null 2>&1; then
  sleep 0.6
  echo "-> Triggering test Notification Toast..."
  notify-send -a "Discover" -i system-software-update \
    "System Updates Ready" \
    "Alistair QA · KDE Plasma 6 · 3 packages ready to install" || true
fi

# Trigger a real Plasma OSD
QDBUS="$(command -v qdbus6 || command -v qdbus-qt6 || command -v qdbus || true)"
if [[ -n "$QDBUS" ]]; then
  sleep 0.4
  echo "-> Triggering test Plasma OSD..."
  "$QDBUS" org.kde.plasmashell /org/kde/osdService showText audio-volume-high "Alistair OSD · 74%" >/dev/null 2>&1 || true
fi

echo "✓ QA suite launched. Check:"
echo "  • Active vs Inactive titlebar contrast (click between Dolphin & System Settings)"
echo "  • Unselected sidebar & folder label readability"
echo "  • Notification toast & OSD 6px corners + crisp 1px outer hairline"
echo "  • Swap window buttons Left/Right in System Settings -> Window Decorations -> Titlebar Buttons"
