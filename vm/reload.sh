#!/usr/bin/env bash
# Fast edit -> build -> cache-clear -> live Plasma 6 reload loop.
# Usage: ./vm/reload.sh [graphite|moss] [--no-build] [--restart-shell]
set -euo pipefail

if [[ "$(uname -s)" != "Linux" ]]; then
  echo "This script runs INSIDE your Linux KDE Plasma 6 VM, not on macOS." >&2
  echo "See docs/DEV_SETUP.md to boot your Fedora KDE VM in UTM first." >&2
  exit 1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
LOCAL_SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
CACHE_DIR="${XDG_CACHE_HOME:-$HOME/.cache}"

FLAVOR="graphite"
NO_BUILD=0
RESTART_SHELL=0

for arg in "$@"; do
  case "$arg" in
    graphite|moss) FLAVOR="$arg" ;;
    --no-build) NO_BUILD=1 ;;
    --restart-shell) RESTART_SHELL=1 ;;
    -h|--help)
      echo "Usage: $0 [graphite|moss] [--no-build] [--restart-shell]"
      exit 0
      ;;
    *)
      echo "Unknown argument: $arg" >&2
      exit 1
      ;;
  esac
done

if [[ "$FLAVOR" == "moss" ]]; then
  SCHEME_ID="AlistairMoss"
  AURORAE_ID="alistair-moss"
  LNF_ID="org.alistair.moss"
  ICON_THEME_ID="Alistair-Moss"
  KICKOFF_ICON="alistair-start-moss"
else
  SCHEME_ID="AlistairGraphite"
  AURORAE_ID="alistair-graphite"
  LNF_ID="org.alistair.graphite"
  ICON_THEME_ID="Alistair-Graphite"
  KICKOFF_ICON="alistair-start-graphite"
fi

QDBUS="$(command -v qdbus6 || command -v qdbus-qt6 || command -v qdbus || true)"

if [[ "$NO_BUILD" -eq 0 ]]; then
  echo "-> Rebuilding & validating Alistair from tokens/tokens.json..."
  python3 "$REPO_ROOT/build/generate.py"
  python3 "$REPO_ROOT/build/validate.py"
fi

# Refresh symlinks in case new files/flavors were added
mkdir -p \
  "$LOCAL_SHARE/color-schemes" \
  "$LOCAL_SHARE/plasma/desktoptheme" \
  "$LOCAL_SHARE/plasma/look-and-feel" \
  "$LOCAL_SHARE/aurorae/themes" \
  "$LOCAL_SHARE/wallpapers" \
  "$LOCAL_SHARE/icons/hicolor/scalable/apps" \
  "$LOCAL_SHARE/konsole" \
  "$LOCAL_SHARE/yakuake/skins" \
  "$LOCAL_SHARE/org.kde.syntax-highlighting/themes" \
  "$HOME/.config/ghostty/themes" \
  "$HOME/.config/kitty/themes" \
  "$HOME/.config/alacritty/themes" \
  "$HOME/.config/tmux/themes" \
  "$HOME/.config/gtk-3.0" \
  "$HOME/.config/gtk-4.0"

for f in "$REPO_ROOT"/dist/color-schemes/*.colors; do
  [[ -e "$f" ]] && ln -sfn "$f" "$LOCAL_SHARE/color-schemes/$(basename "$f")"
done
for f in "$REPO_ROOT"/dist/konsole/*.colorscheme "$REPO_ROOT"/dist/konsole/*.profile; do
  [[ -e "$f" ]] && ln -sfn "$f" "$LOCAL_SHARE/konsole/$(basename "$f")"
done
for d in "$REPO_ROOT"/dist/yakuake/skins/*; do
  [[ -d "$d" ]] && ln -sfn "$d" "$LOCAL_SHARE/yakuake/skins/$(basename "$d")"
done
for f in "$REPO_ROOT"/dist/org.kde.syntax-highlighting/themes/*.theme; do
  [[ -e "$f" ]] && ln -sfn "$f" "$LOCAL_SHARE/org.kde.syntax-highlighting/themes/$(basename "$f")"
done
for f in "$REPO_ROOT"/dist/extras/ghostty/*; do
  [[ -f "$f" ]] && ln -sfn "$f" "$HOME/.config/ghostty/themes/$(basename "$f")"
done
for f in "$REPO_ROOT"/dist/extras/kitty/*; do
  [[ -f "$f" ]] && ln -sfn "$f" "$HOME/.config/kitty/themes/$(basename "$f")"
done
for f in "$REPO_ROOT"/dist/extras/alacritty/*; do
  [[ -f "$f" ]] && ln -sfn "$f" "$HOME/.config/alacritty/themes/$(basename "$f")"
done
for f in "$REPO_ROOT"/dist/extras/tmux/*; do
  [[ -f "$f" ]] && ln -sfn "$f" "$HOME/.config/tmux/themes/$(basename "$f")"
done

# Install SDDM themes into /usr/share/sddm/themes on the VM (real copies so the `sddm` user can read them)
if sudo -n true 2>/dev/null; then
  sudo mkdir -p /usr/share/sddm/themes /etc/sddm.conf.d
  for d in "$REPO_ROOT"/dist/sddm/themes/*; do
    if [[ -d "$d" ]]; then
      bname="$(basename "$d")"
      sudo rm -rf "/usr/share/sddm/themes/$bname"
      sudo cp -R "$d" "/usr/share/sddm/themes/$bname"
      sudo chmod -R a+rX "/usr/share/sddm/themes/$bname"
    fi
  done
  printf '[Theme]\nCurrent=%s\n' "$AURORAE_ID" | sudo tee /etc/sddm.conf.d/20-alistair.conf >/dev/null
fi
[[ -d "$REPO_ROOT/dist/plasma/desktoptheme/alistair" ]] && ln -sfn "$REPO_ROOT/dist/plasma/desktoptheme/alistair" "$LOCAL_SHARE/plasma/desktoptheme/alistair"
for d in "$REPO_ROOT"/dist/plasma/look-and-feel/*; do
  [[ -d "$d" ]] && ln -sfn "$d" "$LOCAL_SHARE/plasma/look-and-feel/$(basename "$d")"
done
for d in "$REPO_ROOT"/dist/aurorae/themes/*; do
  [[ -d "$d" ]] && ln -sfn "$d" "$LOCAL_SHARE/aurorae/themes/$(basename "$d")"
done
for d in "$REPO_ROOT"/dist/wallpapers/*; do
  [[ -d "$d" ]] && ln -sfn "$d" "$LOCAL_SHARE/wallpapers/$(basename "$d")"
done
for f in "$REPO_ROOT"/dist/icons/hicolor/scalable/apps/*.svg; do
  [[ -e "$f" ]] && ln -sfn "$f" "$LOCAL_SHARE/icons/hicolor/scalable/apps/$(basename "$f")"
done

# Symlink self-contained Alistair-Graphite & Alistair-Moss icon themes directly (identical to KDE Store install)
for d in "$REPO_ROOT"/dist/icons/Alistair-*; do
  [[ -d "$d" ]] || continue
  target="$LOCAL_SHARE/icons/$(basename "$d")"
  [[ -d "$target" && ! -L "$target" ]] && rm -rf "$target"
  ln -sfn "$d" "$target"
done

# Apply flavor GTK3 & GTK4/Libadwaita parity CSS
if [[ -f "$REPO_ROOT/dist/gtk/$AURORAE_ID/gtk-3.0/gtk.css" ]]; then
  ln -sfn "$REPO_ROOT/dist/gtk/$AURORAE_ID/gtk-3.0/gtk.css" "$HOME/.config/gtk-3.0/gtk.css"
fi
if [[ -f "$REPO_ROOT/dist/gtk/$AURORAE_ID/gtk-4.0/gtk.css" ]]; then
  ln -sfn "$REPO_ROOT/dist/gtk/$AURORAE_ID/gtk-4.0/gtk.css" "$HOME/.config/gtk-4.0/gtk.css"
fi

# Update hicolor icon index if gtk-update-icon-cache is installed
if command -v gtk-update-icon-cache >/dev/null 2>&1 && [[ -f /usr/share/icons/hicolor/index.theme ]]; then
  cp -n /usr/share/icons/hicolor/index.theme "$LOCAL_SHARE/icons/hicolor/index.theme" 2>/dev/null || true
  gtk-update-icon-cache -f -t "$LOCAL_SHARE/icons/hicolor" >/dev/null 2>&1 || true
fi

# Clear KDE SVG, Aurorae & icon caches so Plasma and KWin reload updated SVGs immediately
echo "-> Clearing Plasma, Aurorae & Icon caches..."
rm -f "$CACHE_DIR"/plasma_theme_*.kcache \
      "$CACHE_DIR"/plasma-svgelements-* \
      "$CACHE_DIR"/ksvg* \
      "$CACHE_DIR"/icon-cache.kcache 2>/dev/null || true
rm -rf "$CACHE_DIR"/kwin/qmlcache 2>/dev/null || true

# Apply Color Scheme (bounce via BreezeDark so edits to the same flavor always rewrite kdeglobals)
if command -v plasma-apply-colorscheme >/dev/null 2>&1; then
  echo "-> Applying color scheme: $SCHEME_ID"
  plasma-apply-colorscheme BreezeDark >/dev/null 2>&1 || true
  plasma-apply-colorscheme "$SCHEME_ID" || true
fi

# Apply Alistair icon overlay (inherits Papirus-Dark + flavor Horns & Hex Ring Kickoff logo + flavor folders)
if command -v kwriteconfig6 >/dev/null 2>&1; then
  kwriteconfig6 --file kdeglobals --group Icons --key Theme "$ICON_THEME_ID"
  # Ensure Breeze-native Qt widget style and Noto Sans / JetBrains Mono fonts
  kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
  kwriteconfig6 --file kdeglobals --group General --key font "Noto Sans,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
  kwriteconfig6 --file kdeglobals --group General --key fixed "JetBrains Mono,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"

  # Point Konsole at the flavor's packaged profile (matches Global Theme contents/defaults)
  kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile "${SCHEME_ID}.profile"
fi

# Force Plasma Desktop Theme reload (bounce via breeze-dark -> alistair so SVGs re-read from disk)
if command -v plasma-apply-desktoptheme >/dev/null 2>&1; then
  echo "-> Reloading Plasma Style: alistair"
  plasma-apply-desktoptheme breeze-dark >/dev/null 2>&1 || true
  plasma-apply-desktoptheme alistair || true
fi

# Apply flavor-matched symmetric Aurorae decoration & Global Theme metadata
# Bounce briefly through Breeze so KWin always flushes cached Aurorae decoration SVGs
if [[ -f "$REPO_ROOT/dist/aurorae/themes/$AURORAE_ID/decoration.svg" ]] && command -v kwriteconfig6 >/dev/null 2>&1; then
  echo "-> Configuring KWin Aurorae decoration: $AURORAE_ID"
  if [[ -n "$QDBUS" ]]; then
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme Breeze
    "$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
    sleep 0.25
  fi
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
  kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme "__aurorae__svg__$AURORAE_ID"
  kwriteconfig6 --file ksplashrc --group KSplash --key Theme "$LNF_ID"
  kwriteconfig6 --file kdeglobals --group KDE --key LookAndFeelPackage "$LNF_ID"
fi

# Reconfigure KWin cleanly and notify KIconLoader so KWin refreshes window titlebar icons too
if command -v dbus-send >/dev/null 2>&1; then
  for grp in 0 1 2 3 4 5; do
    dbus-send --session --type=signal /KIconLoader org.kde.KIconLoader.iconChanged int32:$grp >/dev/null 2>&1 || true
  done
fi
if [[ -n "$QDBUS" ]]; then
  echo "-> Reconfiguring KWin..."
  "$QDBUS" org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
fi

# Optional full plasmashell restart (before live PlasmaShell wallpaper & Kickoff updates)
if [[ "$RESTART_SHELL" -eq 1 ]]; then
  echo "-> Restarting plasmashell..."
  if systemctl --user is-active plasma-plasmashell.service >/dev/null 2>&1; then
    systemctl --user restart plasma-plasmashell.service
  elif command -v kquitapp6 >/dev/null 2>&1; then
    kquitapp6 plasmashell || true
    nohup plasmashell >/dev/null 2>&1 &
  fi
  # Wait up to 8 seconds for plasmashell D-Bus interface to come back
  if [[ -n "$QDBUS" ]]; then
    for _ in $(seq 1 16); do
      "$QDBUS" org.kde.plasmashell /PlasmaShell >/dev/null 2>&1 && break
      sleep 0.5
    done
  else
    sleep 2
  fi
fi

# Apply custom Alistair matte wallpaper (desktop + Lock Screen)
WP_PATH="$LOCAL_SHARE/wallpapers/$SCHEME_ID"
if [[ -d "$WP_PATH" ]] && command -v plasma-apply-wallpaperimage >/dev/null 2>&1; then
  echo "-> Applying matte wallpaper: $SCHEME_ID"
  plasma-apply-wallpaperimage "$WP_PATH" >/dev/null 2>&1 || \
    plasma-apply-wallpaperimage "$WP_PATH/contents/images/1920x1080.png" >/dev/null 2>&1 || true
fi
if [[ -f "$WP_PATH/contents/images/1920x1080.png" ]] && command -v kwriteconfig6 >/dev/null 2>&1; then
  kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "file://$WP_PATH/contents/images/1920x1080.png"
fi

# Ensure Kickoff uses standard `start-here-kde-symbolic` so Alistair-Graphite / Alistair-Moss
# icon themes automatically render the Horns & Hex Ring in the active flavor's colors
if [[ -n "$QDBUS" ]]; then
  echo "-> Ensuring Kickoff uses standard icon (start-here-kde-symbolic)..."
  "$QDBUS" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "
    var pList = panels();
    for (var i = 0; i < pList.length; i++) {
      var widgets = pList[i].widgets();
      for (var j = 0; j < widgets.length; j++) {
        var w = widgets[j];
        if (w.type === 'org.kde.plasma.kickoff') {
          w.currentConfigGroup = ['General'];
          w.writeConfig('icon', 'start-here-kde-symbolic');
        }
      }
    }
  " >/dev/null 2>&1 || true
fi

echo "✓ Live reload complete ($SCHEME_ID)."
