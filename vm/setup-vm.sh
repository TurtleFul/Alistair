#!/usr/bin/env bash
# One-time provisioning script for the Alistair KDE Plasma 6 test VM.
# Installs KDE Plasma SDK dev tools, Papirus-Dark icons, and symlinks `dist/`
# straight into `~/.local/share/` for instant host-to-VM iteration.
set -euo pipefail

if [[ "$(uname -s)" != "Linux" ]]; then
  echo "This script runs INSIDE your Linux KDE Plasma 6 VM, not on macOS." >&2
  echo "See docs/DEV_SETUP.md to create the Fedora KDE VM in UTM and mount this folder first." >&2
  exit 1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
WITH_INKSCAPE=0
SKIP_PKGS=0

for arg in "$@"; do
  case "$arg" in
    --with-inkscape) WITH_INKSCAPE=1 ;;
    --skip-packages) SKIP_PKGS=1 ;;
    -h|--help)
      echo "Usage: $0 [--with-inkscape] [--skip-packages]"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

echo "== Alistair Plasma 6 VM Setup =="
echo "Repo root: $REPO_ROOT"

if [[ "$SKIP_PKGS" -eq 0 ]]; then
  if command -v dnf >/dev/null 2>&1; then
    echo "-> Detected Fedora (dnf). Installing Plasma 6 dev tools & Papirus icons..."
    PKGS=(
      plasma-sdk
      papirus-icon-theme
      papirus-icon-theme-dark
      python3
      libnotify
      qt6-qttools
      gtk3-devel
      gtk4-devel
    )
    [[ "$WITH_INKSCAPE" -eq 1 ]] && PKGS+=(inkscape)
    sudo dnf install -y "${PKGS[@]}"
  elif command -v apt-get >/dev/null 2>&1; then
    echo "-> Detected Debian/Ubuntu/KDE Neon (apt). Installing Plasma 6 dev tools & Papirus icons..."
    sudo apt-get update
    PKGS=(
      plasma-sdk
      papirus-icon-theme
      python3
      libnotify-bin
      qdbus-qt6
      gtk-3-examples
      gtk-4-examples
    )
    [[ "$WITH_INKSCAPE" -eq 1 ]] && PKGS+=(inkscape)
    sudo apt-get install -y "${PKGS[@]}"
  elif command -v pacman >/dev/null 2>&1; then
    echo "-> Detected Arch/EndeavourOS (pacman). Installing Plasma 6 dev tools & Papirus icons..."
    PKGS=(
      plasma-sdk
      papirus-icon-theme
      python
      libnotify
      qt6-tools
      gtk3-demos
      gtk4-demos
    )
    [[ "$WITH_INKSCAPE" -eq 1 ]] && PKGS+=(inkscape)
    sudo pacman -S --needed --noconfirm "${PKGS[@]}"
  else
    echo "!! Unsupported package manager. Install manually: plasma-sdk, papirus-icon-theme, python3, libnotify"
  fi
fi

# Compile theme artifacts if dist/ is empty or stale
echo "-> Compiling & validating Alistair theme packages..."
python3 "$REPO_ROOT/build/generate.py"
python3 "$REPO_ROOT/build/validate.py"

# Helper to create clean symlinks
link_item() {
  local src="$1"
  local dst="$2"
  mkdir -p "$(dirname "$dst")"
  if [[ -L "$dst" || -e "$dst" ]]; then
    rm -rf "$dst"
  fi
  ln -s "$src" "$dst"
  echo "  linked: $dst -> $src"
}

echo "-> Creating live symlinks into ~/.local/share/..."
LOCAL_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"

# Color schemes
for f in "$REPO_ROOT"/dist/color-schemes/*.colors; do
  [[ -e "$f" ]] || continue
  link_item "$f" "$LOCAL_SHARE/color-schemes/$(basename "$f")"
done

# Plasma Desktop Theme
if [[ -d "$REPO_ROOT/dist/plasma/desktoptheme/alistair" ]]; then
  link_item "$REPO_ROOT/dist/plasma/desktoptheme/alistair" "$LOCAL_SHARE/plasma/desktoptheme/alistair"
fi

# Aurorae Window Decorations (all flavors)
for d in "$REPO_ROOT"/dist/aurorae/themes/*; do
  [[ -d "$d" ]] || continue
  link_item "$d" "$LOCAL_SHARE/aurorae/themes/$(basename "$d")"
done

# Konsole color schemes & profiles
for f in "$REPO_ROOT"/dist/konsole/*.colorscheme "$REPO_ROOT"/dist/konsole/*.profile; do
  [[ -e "$f" ]] || continue
  link_item "$f" "$LOCAL_SHARE/konsole/$(basename "$f")"
done

# Kate / KWrite / KDevelop syntax themes
for f in "$REPO_ROOT"/dist/org.kde.syntax-highlighting/themes/*.theme; do
  [[ -e "$f" ]] || continue
  link_item "$f" "$LOCAL_SHARE/org.kde.syntax-highlighting/themes/$(basename "$f")"
done

# Ghostty terminal themes
for f in "$REPO_ROOT"/dist/extras/ghostty/*; do
  [[ -f "$f" ]] || continue
  link_item "$f" "$HOME/.config/ghostty/themes/$(basename "$f")"
done

# Global Themes (Look & Feel)
if [[ -d "$REPO_ROOT/dist/plasma/look-and-feel" ]]; then
  for d in "$REPO_ROOT"/dist/plasma/look-and-feel/*; do
    [[ -d "$d" ]] || continue
    link_item "$d" "$LOCAL_SHARE/plasma/look-and-feel/$(basename "$d")"
  done
fi

# Wallpapers
if [[ -d "$REPO_ROOT/dist/wallpapers" ]]; then
  for d in "$REPO_ROOT"/dist/wallpapers/*; do
    [[ -d "$d" ]] || continue
    link_item "$d" "$LOCAL_SHARE/wallpapers/$(basename "$d")"
  done
fi

# Kickoff Brand Mark Icons & Inheriting Icon Themes
if [[ -d "$REPO_ROOT/dist/icons/hicolor/scalable/apps" ]]; then
  for f in "$REPO_ROOT"/dist/icons/hicolor/scalable/apps/*.svg; do
    [[ -e "$f" ]] || continue
    link_item "$f" "$LOCAL_SHARE/icons/hicolor/scalable/apps/$(basename "$f")"
  done
fi
for d in "$REPO_ROOT"/dist/icons/Alistair-*; do
  [[ -d "$d" ]] || continue
  link_item "$d" "$LOCAL_SHARE/icons/$(basename "$d")"
done

echo ""
echo "✓ Setup complete!"
echo "Next steps:"
echo "  1. Apply Graphite (Primary):  $REPO_ROOT/vm/reload.sh graphite"
echo "  2. Apply Moss (Flavor):       $REPO_ROOT/vm/reload.sh moss"
echo "  3. Launch QA test suite:      $REPO_ROOT/vm/open-qa-apps.sh"
echo ""
echo "Optional (matching Papirus folder colors):"
echo "  Install papirus-folders from https://github.com/PapirusDevelopmentTeam/papirus-folders"
echo "  Graphite: papirus-folders -C violet --theme Papirus-Dark"
echo "  Moss:     papirus-folders -C green  --theme Papirus-Dark"
