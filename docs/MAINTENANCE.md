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

## 4. Releasing Updates (GitHub Actions CI + KDE Store)

### One-Click Release via GitHub Actions (Recommended)
1. Push your changes to `main` (every push automatically runs `build/generate.py`, `build/validate.py`, and `build/package_release.py` in CI).
2. In GitHub → **Actions → Build, Validate & Release Alistair → Run workflow**, enter the new version (e.g. `0.2.0`), and click **Run workflow**.
   - CI automatically updates `tokens/tokens.json`, validates all WCAG & SVG gates, commits `Release v0.2.0`, pushes tag `v0.2.0`, and publishes a **GitHub Release** containing:
     - `alistair-kde-v0.2.0.tar.gz` (full suite bundle)
     - All 15 individual KDE Store archives as versioned `.tgz` files (`alistair-global-theme-graphite-v0.2.0.tgz`, `alistair-plasma-style-v0.2.0.tgz`, etc. — single-dot `.tgz` prevents Pling's duplicate-filename `.tar-<timestamp>.gz` bug that breaks `kpackagetool6`)
     - `SHA256SUMS.txt` and `kde-store-manifest.json`
3. *(Or release locally from terminal:)* bump `meta.version` in `tokens/tokens.json`, commit to `main`, and run `git tag v0.2.0 && git push origin main --tags`.

### Updating KDE Store (`store.kde.org`)
OpenDesktop / Pling does not currently provide an official public CI upload API, and its **"Add URL"** (`file/link/`) option is **omitted from KDE's OCS v1 API (`api.kde-look.org`)** — meaning KDE Plasma's **Get New...** (KNewStuff) installer requires direct file uploads (`downloadway1 = 1` with an MD5 hash).

Because GitHub Actions automatically builds and attaches all 15 modular `.tar.gz` archives to each GitHub Release, updating KDE Store is quick and selective:
- Download only the sub-package archive(s) that changed from the GitHub Release (e.g. if you only tweaked colors, you only need `alistair-color-schemes.tar.gz` for `p/2385623`).
- Upload the new `.tar.gz` via **Add File(s)** on [opendesktop.org/u/TurtleFul/products](https://www.opendesktop.org/u/TurtleFul/products) and remove the old file (remember to keep **`Plasma 5, Plasma 6`** selected under `Plasma Versions` on **Alistair Plasma Style**, `p/2385626`).
- Uploading a new file + bumping the version on OpenDesktop also triggers System Settings' **"Update available"** badge for existing KDE Store users.

### KDE Store Product Registry
All 15 product IDs are tracked in `tokens/tokens.json` (`meta.kdeStore`), and `build/emit_global_theme.py` automatically wires the 5 core `X-KPackage-Dependencies` (`kns://...`) into both Global Themes.
