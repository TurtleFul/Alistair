# Alistair — Modern Matte KDE Plasma 6 Theme

**Alistair** is a cohesive, token-driven **KDE Plasma 6** theme family built for crisp readability, minimal rounding, zero missing UI elements, and effortless long-term maintenance.

It ships in two curated matte dark flavors compiled from a single canonical design token file ([tokens/tokens.json](tokens/tokens.json)):

- **Alistair Graphite** *(Primary)* — Cast-free neutral matte charcoal (`#141417` → `#27272E`) with amethyst purple highlights (`#A680F7` / `#5B3FA6`), forest green positive states, and warm wheat accents.
- **Alistair Moss** *(Flavor)* — Warm earthy matte forest charcoal (`#151816` → `#282E2A`) with deep pine accents (`#66A36D` / `#3A6942`), muted moss-eucalyptus folders (`#518472`), and warm wheat highlights.

---

## What's Included

### Core KDE Plasma 6 Suite (100% self-contained for KDE Store)
- **Global Themes (`Plasma/LookAndFeel`):** `org.alistair.graphite` & `org.alistair.moss` with desktop previews and custom QML Splash Screens featuring the **Horns & Hex Ring** emblem.
- **Plasma 6 Color Schemes:** Full WCAG AAA primary/secondary text contrast (`12.2–15.5:1` primary, `8.7–9.6:1` secondary) across QtWidgets, Kirigami, and Breeze.
- **Plasma 6 Desktop Style (`alistair`):** 21 QtSvg-safe dynamic `ColorScheme-*` SVGs (docked & floating panels, Kickoff, OSD, tooltips, borderless matte sliders, scrollbars, tabs) with `fallback-theme=breeze-dark` so future Plasma widgets never break.
- **Symmetric Aurorae Window Decorations:** Shadow-free crisp `1px` outer hairlines, `6px` rounded top corners, subtle `3px` bottom corners, flush `0px` maximized edges, and full Left/Right titlebar button symmetry across all 9 KWin buttons.
- **Self-Contained Icon Overlays (`Alistair-Graphite`, `Alistair-Moss`):** Inherit `Papirus-Dark` while providing flavor-matched scalable Kickoff logos, Dolphin app icons, and 40+ folder icons with zero install-time scripts.
- **Custom Matte Wallpapers:** Banding-free 1920×1080 dark geometric wallpapers for both flavors.
- **SDDM Qt6 Login Themes:** Minimal matte login screen with live clock, password focus ring, session switcher, and color-accented power actions.

### App & Developer Ecosystem
- **Application Style:** Native **Breeze** (zero missing widgets or Qt ABI breakage) + lightweight **GTK3 & GTK4 / Libadwaita** parity CSS.
- **Konsole & Yakuake:** Matching `.colorscheme`, `.profile` (wired into Global Theme defaults), and native Yakuake skins.
- **Kate / KWrite / KDevelop:** Native `KSyntaxHighlighting` `.theme` files.
- **Terminal & Multiplexer Extras:** Ready-to-use themes for **Ghostty**, **Kitty**, **Alacritty**, and **Tmux**.

---

## Quick Installation (Linux / KDE Plasma 6)

### Prerequisites
Install the companion `Papirus-Dark` icon theme (inherited by `Alistair-Graphite` / `Alistair-Moss`):

```bash
# Fedora
sudo dnf install papirus-icon-theme-dark

# Arch / EndeavourOS
sudo pacman -S papirus-icon-theme

# Debian / Ubuntu / KDE Neon
sudo apt install papirus-icon-theme
```

### Install Everything (`install.sh`)
```bash
# Build from tokens/tokens.json (optional if using a release tarball)
python3 build/generate.py

# Install both flavors locally (~/.local/share + app extras) and apply Graphite
./install.sh --apply

# Or install a single flavor, or include the Qt6 SDDM login themes:
./install.sh --flavor=moss --apply
./install.sh --sddm
```

Then open **System Settings → Colors & Themes → Global Theme** to switch freely between **Alistair Graphite** and **Alistair Moss**.

### Activating Terminal Extras
- **Ghostty:** Add `theme = alistair-graphite` (or `alistair-moss`) to `~/.config/ghostty/config`
- **Kitty:** Add `include ~/.config/kitty/themes/alistair-graphite.conf` to `~/.config/kitty/kitty.conf`
- **Alacritty:** Add `general.import = ["~/.config/alacritty/themes/alistair-graphite.toml"]` to `~/.config/alacritty/alacritty.toml`
- **Tmux:** Add `source-file ~/.config/tmux/themes/alistair-graphite.conf` to `~/.tmux.conf`
- **Kate / KWrite:** Select **Alistair Graphite** or **Alistair Moss** under **Settings → Color Themes**

### Uninstall
```bash
./uninstall.sh          # local install
sudo ./uninstall.sh --system
```

---

## Development & Packaging

- **Design Tokens:** Edit [tokens/tokens.json](tokens/tokens.json) (documented in [tokens/schema.md](tokens/schema.md)).
- **Compile & Validate:**
  ```bash
  python3 build/generate.py && python3 build/validate.py
  ```
- **Local Design Studio:** Open `docs/preview/index.html` in any browser to inspect every component & token live.
- **Live Plasma 6 VM Loop:** See [docs/DEV_SETUP.md](docs/DEV_SETUP.md) (`./vm/sync-and-reload.sh [graphite|moss]`).
- **Release & KDE Store Tarballs:**
  ```bash
  python3 build/package_release.py
  ```
- **Long-Term Maintenance & Plasma Upgrades:** See [docs/MAINTENANCE.md](docs/MAINTENANCE.md).

## License
Released under **GPL-3.0-or-later** (compatible with KDE Plasma and `Papirus-Dark`).
