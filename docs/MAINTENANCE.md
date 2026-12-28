# Alistair Maintenance & Release Guide

This guide explains how to evolve **Alistair** safely across future KDE Plasma 6.x releases, tweak colors or geometry from a single source of truth, and publish clean packages to **KDE Store** (`store.kde.org`) and **GitHub Releases**.

---

## 1. Architecture & Single Source of Truth

Every generated artifact under `dist/` is compiled deterministically from [tokens/tokens.json](../tokens/tokens.json) via pure Python stdlib (zero third-party build dependencies):

| Module | Outputs |
|---|---|
| [build/generate.py](../build/generate.py) | Orchestrator + `.colors` schemes + `docs/preview/tokens-data.js` |
| [build/emit_plasma_style.py](../build/emit_plasma_style.py) | `dist/plasma/desktoptheme/alistair/` (21 dynamic SVGs + `breeze-dark` fallback) |
| [build/emit_aurorae.py](../build/emit_aurorae.py) | `dist/aurorae/themes/alistair-{graphite,moss}/` (symmetric 9-button Aurorae) |
| [build/emit_icons.py](../build/emit_icons.py) | `dist/icons/Alistair-{Graphite,Moss}/` (self-contained scalable Kickoff, Dolphin & folders) |
| [build/emit_global_theme.py](../build/emit_global_theme.py) | `dist/wallpapers/` + `dist/plasma/look-and-feel/org.alistair.{graphite,moss}/` + Splash QML & previews |
| [build/emit_sddm.py](../build/emit_sddm.py) | `dist/sddm/themes/alistair-{graphite,moss}/` (Qt6 SDDM login themes + previews) |
| [build/emit_gtk.py](../build/emit_gtk.py) | `dist/gtk/alistair-{graphite,moss}/gtk-{3.0,4.0}/gtk.css` |
| [build/emit_apps.py](../build/emit_apps.py) | Konsole `.colorscheme`/`.profile`, Yakuake skins, Kate `.theme`, Ghostty, Kitty, Alacritty, Tmux |
| [build/validate.py](../build/validate.py) | Automated WCAG AAA/AA contrast, QtSvg safety, metadata, symmetry & asset gates |
| [build/package_release.py](../build/package_release.py) | Builds ready-to-upload KDE Store category tarballs + full GitHub release archive |

**Never edit files inside `dist/` directly** — edit `tokens/tokens.json` or the relevant `build/emit_*.py` module, then run:

```bash
python3 build/generate.py && python3 build/validate.py
```

---

## 2. Common Tweaks

- **Adjust colors or add a new flavor (e.g., Light mode):**
  1. Update or add an entry under `flavors` in `tokens/tokens.json`.
  2. Add a matching folder/Dolphin palette entry in `FLAVOR_ICON_PALETTES` inside `build/emit_icons.py`.
  3. Run `python3 build/generate.py && python3 build/validate.py`. The WCAG validator immediately flags any contrast regressions (`< 10:1` primary text, `< 7:1` secondary text, `< 4.5:1` semantic badges).
- **Toggle Aurorae window shadows:**
  - Set `geometry.chrome.shadowSize` in `tokens/tokens.json` to `0` (shadow-free matte, default) or `18` (soft 6-layer matte shadow).
- **Test changes live in the UTM Plasma 6 VM:**
  ```bash
  ./vm/sync-and-reload.sh graphite --restart-shell
  ./vm/sync-and-reload.sh moss --restart-shell
  ```

---

## 3. KDE Plasma 6.x Upgrade Checklist

Whenever a new Plasma minor/major release lands (e.g., Plasma 6.9, 6.10, or 7.0), verify:

1. **Plasma Style fallback:** Confirm `fallback-theme=breeze-dark` in `dist/plasma/desktoptheme/alistair/plasmarc` still resolves new widgets cleanly without visual regressions.
2. **Aurorae / KDecoration3:** Verify `metadata.desktop` + `metadata.json` still register in **System Settings → Window Decorations** and check Left/Right button swapping (`Configure Titlebar Buttons`).
3. **Global Theme `contents/defaults`:** Verify switching **Alistair Graphite ↔ Alistair Moss** in **System Settings → Global Theme** updates Color Scheme, Plasma Style, Aurorae, Icons, Wallpaper, Splash Screen, and Konsole profile cleanly.
4. **SDDM Qt6 Greeter:** Test both themes with zero QML errors:
   ```bash
   sddm-greeter-qt6 --test-mode --theme /usr/share/sddm/themes/alistair-graphite
   sddm-greeter-qt6 --test-mode --theme /usr/share/sddm/themes/alistair-moss
   ```
5. **Splash Screen:** Click the preview play button (▶) on both cards in **System Settings → Splash Screen**.

---

## 4. Publishing to KDE Store (`store.kde.org`) & GitHub Releases

1. Bump `meta.version` in `tokens/tokens.json`.
2. Generate all release archives:
   ```bash
   python3 build/package_release.py
   ```
3. Upload the individual archives from `release/kde-store/` to their matching **store.kde.org** categories:
   - `alistair-color-schemes-*.tar.gz` → **Plasma Color Schemes**
   - `alistair-plasma-style-*.tar.gz` → **Plasma Styles**
   - `alistair-aurorae-{graphite,moss}-*.tar.gz` → **Window Decorations**
   - `alistair-icons-{graphite,moss}-*.tar.gz` → **Full Icon Themes** *(list `Papirus-Dark` as recommended companion)*
   - `alistair-wallpaper-{graphite,moss}-*.tar.gz` → **Wallpapers**
   - `alistair-sddm-{graphite,moss}-*.tar.gz` → **SDDM Login Themes**
   - `alistair-konsole-*.tar.gz` → **Konsole Color Schemes**
   - `alistair-yakuake-{graphite,moss}-*.tar.gz` → **Yakuake Skins**
4. Finally, upload `alistair-global-theme-{graphite,moss}-*.tar.gz` to **Global Themes** and link the above product IDs as **Dependencies** on `store.kde.org` (`kns://` links) so clicking **Install** inside **System Settings → Get New Global Themes** pulls the full Alistair suite automatically.
5. Attach `release/alistair-kde-v<version>.tar.gz` to the corresponding **GitHub Release** for users who prefer `./install.sh` (including GTK3/4 CSS, Kate themes, Ghostty, Kitty, Alacritty, and Tmux).
