#!/usr/bin/env bash
# End-user installer for Alistair KDE Plasma 6 Theme (Graphite Primary & Moss Flavor).
#
# Usage:
#   ./install.sh [--local|--system] [--flavor all|graphite|moss] [--apply] [--no-gtk]
set -euo pipefail

if [[ "$(uname -s)" != "Linux" ]]; then
  echo "Alistair install.sh targets Linux KDE Plasma 6 systems." >&2
  echo "To test on macOS with UTM, use: ./vm/sync-and-reload.sh" >&2
  exit 1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
DIST_DIR="$SCRIPT_DIR/dist"
MODE="local"
FLAVOR="all"
APPLY=0
INSTALL_GTK=1
INSTALL_SDDM=0

for arg in "$@"; do
  case "$arg" in
    --local) MODE="local" ;;
    --system) MODE="system" ;;
    --flavor=*) FLAVOR="${arg#*=}" ;;
    --apply) APPLY=1 ;;
    --no-gtk) INSTALL_GTK=0 ;;
    --sddm) INSTALL_SDDM=1 ;;
    -h|--help)
      cat <<EOF
Alistair KDE Plasma 6 Theme Installer

Usage: $0 [options]
  --local                Install into ~/.local/share (default, no root needed)
  --system               Install system-wide into /usr/share (requires sudo/root)
  --flavor=all|graphite|moss
                         Which flavor(s) to install (default: all)
  --apply                Apply the installed flavor immediately via Plasma 6 tools
  --sddm                 Also install Qt6 SDDM login themes into /usr/share/sddm/themes (uses sudo)
  --no-gtk               Skip GTK3 / GTK4 parity CSS in ~/.config/gtk-{3.0,4.0}/
EOF
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

case "$FLAVOR" in
  all|graphite|moss) ;;
  *) echo "Invalid --flavor '$FLAVOR' (expected: all, graphite, moss)" >&2; exit 1 ;;
esac

# Build dist/ automatically if missing
if [[ ! -d "$DIST_DIR/color-schemes" || ! -d "$DIST_DIR/plasma/look-and-feel" ]]; then
  echo "-> Building Alistair packages from tokens/tokens.json..."
  python3 "$SCRIPT_DIR/build/generate.py"
fi

if [[ "$MODE" == "system" ]]; then
  SHARE_DIR="/usr/share"
  if [[ "$EUID" -ne 0 ]]; then
    echo "System install requires root privileges. Re-run with sudo." >&2
    exit 1
  fi
else
  SHARE_DIR="${XDG_DATA_HOME:-$HOME/.local/share}"
fi

install_flavor() {
  local key="$1"
  local id kebab lnf ic_theme
  if [[ "$key" == "moss" ]]; then
    id="AlistairMoss"
    kebab="alistair-moss"
    lnf="org.alistair.moss"
    ic_theme="Alistair-Moss"
  else
    id="AlistairGraphite"
    kebab="alistair-graphite"
    lnf="org.alistair.graphite"
    ic_theme="Alistair-Graphite"
  fi

  mkdir -p \
    "$SHARE_DIR/color-schemes" \
    "$SHARE_DIR/konsole" \
    "$SHARE_DIR/yakuake/skins" \
    "$SHARE_DIR/org.kde.syntax-highlighting/themes" \
    "$SHARE_DIR/aurorae/themes" \
    "$SHARE_DIR/wallpapers" \
    "$SHARE_DIR/icons" \
    "$SHARE_DIR/plasma/look-and-feel"

  cp -f "$DIST_DIR/color-schemes/${id}.colors" "$SHARE_DIR/color-schemes/"
  cp -f "$DIST_DIR/konsole/${id}.colorscheme" "$SHARE_DIR/konsole/"
  cp -f "$DIST_DIR/konsole/${id}.profile" "$SHARE_DIR/konsole/"
  rm -rf "$SHARE_DIR/yakuake/skins/${kebab}"
  cp -R "$DIST_DIR/yakuake/skins/${kebab}" "$SHARE_DIR/yakuake/skins/"
  cp -f "$DIST_DIR/org.kde.syntax-highlighting/themes/${id}.theme" "$SHARE_DIR/org.kde.syntax-highlighting/themes/"
  rm -rf "$SHARE_DIR/aurorae/themes/${kebab}"
  cp -R "$DIST_DIR/aurorae/themes/${kebab}" "$SHARE_DIR/aurorae/themes/"
  rm -rf "$SHARE_DIR/wallpapers/${id}"
  cp -R "$DIST_DIR/wallpapers/${id}" "$SHARE_DIR/wallpapers/"
  rm -rf "$SHARE_DIR/icons/${ic_theme}"
  cp -R "$DIST_DIR/icons/${ic_theme}" "$SHARE_DIR/icons/"
  rm -rf "$SHARE_DIR/plasma/look-and-feel/${lnf}"
  cp -R "$DIST_DIR/plasma/look-and-feel/${lnf}" "$SHARE_DIR/plasma/look-and-feel/"

  if [[ "$MODE" == "local" ]]; then
    if [[ -f "$DIST_DIR/extras/ghostty/${kebab}" ]]; then
      mkdir -p "$HOME/.config/ghostty/themes"
      cp -f "$DIST_DIR/extras/ghostty/${kebab}" "$HOME/.config/ghostty/themes/${kebab}"
    fi
    if [[ -f "$DIST_DIR/extras/kitty/${kebab}.conf" ]]; then
      mkdir -p "$HOME/.config/kitty/themes"
      cp -f "$DIST_DIR/extras/kitty/${kebab}.conf" "$HOME/.config/kitty/themes/${kebab}.conf"
    fi
    if [[ -f "$DIST_DIR/extras/alacritty/${kebab}.toml" ]]; then
      mkdir -p "$HOME/.config/alacritty/themes"
      cp -f "$DIST_DIR/extras/alacritty/${kebab}.toml" "$HOME/.config/alacritty/themes/${kebab}.toml"
    fi
    if [[ -f "$DIST_DIR/extras/tmux/${kebab}.conf" ]]; then
      mkdir -p "$HOME/.config/tmux/themes"
      cp -f "$DIST_DIR/extras/tmux/${kebab}.conf" "$HOME/.config/tmux/themes/${kebab}.conf"
    fi
  fi

  if [[ "$MODE" == "system" || "$INSTALL_SDDM" -eq 1 ]]; then
    if [[ -d "$DIST_DIR/sddm/themes/${kebab}" ]]; then
      local sddm_dst="/usr/share/sddm/themes/${kebab}"
      if [[ "$EUID" -eq 0 ]]; then
        mkdir -p /usr/share/sddm/themes
        rm -rf "$sddm_dst"
        cp -R "$DIST_DIR/sddm/themes/${kebab}" "$sddm_dst"
        chmod -R a+rX "$sddm_dst"
      else
        sudo mkdir -p /usr/share/sddm/themes
        sudo rm -rf "$sddm_dst"
        sudo cp -R "$DIST_DIR/sddm/themes/${kebab}" "$sddm_dst"
        sudo chmod -R a+rX "$sddm_dst"
      fi
      echo "  ✓ Installed SDDM Qt6 Login Theme: $sddm_dst"
    fi
  fi

  echo "  ✓ Installed flavor: $id"
}

echo "== Installing Alistair KDE Plasma 6 Theme ($MODE -> $SHARE_DIR) =="

# Shared Plasma Desktop Theme (adapts automatically to Graphite or Moss via ColorScheme CSS)
mkdir -p "$SHARE_DIR/plasma/desktoptheme"
rm -rf "$SHARE_DIR/plasma/desktoptheme/alistair"
cp -R "$DIST_DIR/plasma/desktoptheme/alistair" "$SHARE_DIR/plasma/desktoptheme/"
echo "  ✓ Installed Plasma Style: alistair"

# Shared Kickoff brand mark icons
mkdir -p "$SHARE_DIR/icons/hicolor/scalable/apps"
cp -f "$DIST_DIR"/icons/hicolor/scalable/apps/alistair-start*.svg "$SHARE_DIR/icons/hicolor/scalable/apps/"
echo "  ✓ Installed Kickoff brand icons (Horns & Hex Ring)"

if [[ "$FLAVOR" == "all" || "$FLAVOR" == "graphite" ]]; then
  install_flavor graphite
fi
if [[ "$FLAVOR" == "all" || "$FLAVOR" == "moss" ]]; then
  install_flavor moss
fi

ACTIVE_FLAVOR="graphite"
[[ "$FLAVOR" == "moss" ]] && ACTIVE_FLAVOR="moss"

if [[ "$INSTALL_GTK" -eq 1 && "$MODE" == "local" ]]; then
  mkdir -p "$HOME/.config/gtk-3.0" "$HOME/.config/gtk-4.0"
  cp -f "$DIST_DIR/gtk/alistair-${ACTIVE_FLAVOR}/gtk-3.0/gtk.css" "$HOME/.config/gtk-3.0/gtk.css"
  cp -f "$DIST_DIR/gtk/alistair-${ACTIVE_FLAVOR}/gtk-4.0/gtk.css" "$HOME/.config/gtk-4.0/gtk.css"
  echo "  ✓ Installed GTK3 & GTK4/Libadwaita parity CSS (alistair-${ACTIVE_FLAVOR})"
fi

# Check Papirus-Dark companion icon theme
if [[ ! -d /usr/share/icons/Papirus-Dark && ! -d "$HOME/.local/share/icons/Papirus-Dark" ]]; then
  echo ""
  echo "Note: Recommended icon theme 'Papirus-Dark' was not detected."
  echo "  Fedora: sudo dnf install papirus-icon-theme-dark"
  echo "  Arch:   sudo pacman -S papirus-icon-theme"
  echo "  Ubuntu: sudo apt install papirus-icon-theme"
fi

if [[ "$APPLY" -eq 1 && "$MODE" == "local" ]]; then
  echo "-> Applying Alistair ($ACTIVE_FLAVOR)..."
  LNF_TARGET="org.alistair.${ACTIVE_FLAVOR}"
  if command -v plasma-apply-lookandfeel >/dev/null 2>&1; then
    plasma-apply-lookandfeel -a "$LNF_TARGET" || true
  fi
fi

echo ""
echo "✓ Alistair installation complete!"
echo "  Open System Settings -> Global Theme and select 'Alistair Graphite' or 'Alistair Moss'."
