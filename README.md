<p align="center">
  <img src="src/logo/alistair-logo.svg" alt="Alistair logo" width="84" />
</p>

<h1 align="center">Alistair</h1>

<p align="center">
  A modern, matte dark theme suite for <strong>KDE Plasma 6</strong> built for crisp readability, minimal rounding, and full cross-desktop consistency.
</p>

---

## Flavors

Alistair ships in two curated matte dark flavors:

- **Alistair Graphite** *(Primary)* — Cast-free neutral matte charcoal with amethyst purple highlights, forest green positive states, and warm wheat accents.
- **Alistair Moss** *(Flavor)* — Warm earthy matte forest charcoal with deep pine accents, muted moss folders, and warm wheat highlights.

---

## Screenshots

### Alistair Graphite
![Alistair Graphite Desktop](docs/screenshots/graphite.png)

### Alistair Moss
![Alistair Moss Desktop](docs/screenshots/moss.png)

---

## What's Included

- **Global Themes (`Plasma/LookAndFeel`)** — `Alistair Graphite` and `Alistair Moss`
- **Color Schemes** — High-contrast matte dark palettes for Qt, Kirigami, and Breeze
- **Plasma Style** — Docked & floating panels, Kickoff, tooltips, OSD, notifications, sliders, and scrollbars (with `Breeze Dark` fallback so new Plasma widgets never look broken)
- **Window Decorations (Aurorae)** — Crisp `1px` matte borders, `6px` rounded top corners, subtle `3px` bottom corners, flush maximized edges, and full Left/Right titlebar button symmetry
- **Icon Overlays** — Flavor-matched Kickoff launcher emblem, Dolphin app icon, and folder icons inheriting `Papirus-Dark`
- **Wallpapers** — Matching 1920×1080 dark matte geometric wallpapers for both flavors
- **Splash Screens** — Minimal QML boot splash featuring the Alistair emblem
- **SDDM Login Themes** — Qt6 / Plasma 6 login screens for Graphite and Moss
- **GTK3 & GTK4 / Libadwaita** — Matching colors and minimal corner rounding for GTK apps
- **Terminal & Editor Themes** — **Konsole** (color schemes & profiles), **Yakuake** skins, **Kate / KWrite** syntax themes, plus **Ghostty**, **Kitty**, **Alacritty**, and **Tmux**

---

## Installation

### 1. Install the companion icon theme (`Papirus-Dark`)

Alistair's icon overlays inherit `Papirus-Dark` for application and system icons:

```bash
# Fedora
sudo dnf install papirus-icon-theme-dark

# Arch / EndeavourOS
sudo pacman -S papirus-icon-theme

# Debian / Ubuntu / KDE Neon
sudo apt install papirus-icon-theme
```

### 2. Install Alistair

#### Option A — From GitHub (full suite, including SDDM, GTK & terminal extras)

```bash
git clone https://github.com/TurtleFul/Alistair.git
cd Alistair

# Install both flavors locally and apply Alistair Graphite
./install.sh --apply

# Or apply Alistair Moss directly
./install.sh --flavor=moss --apply

# Optionally install the Qt6 SDDM login themes too (requires sudo)
./install.sh --sddm
```

Then open **System Settings → Colors & Themes → Global Theme** to switch freely between **Alistair Graphite** and **Alistair Moss**.

#### Option B — From KDE Store

Open **System Settings → Colors & Themes → Global Theme → Get New...**, search for **Alistair Graphite** or **Alistair Moss**, and click **Install** — or visit the KDE Store pages directly:

- **Global Themes:** [Alistair Graphite](https://store.kde.org/p/2385637/) · [Alistair Moss](https://store.kde.org/p/2385638/) *(automatically installs the matching Color Scheme, Plasma Style, Aurorae decoration, Icon overlay, Wallpaper & Splash Screen)*
- **SDDM Login Themes:** [Alistair Graphite SDDM](https://store.kde.org/p/2385642/) · [Alistair Moss SDDM](https://store.kde.org/p/2385643/)
- **Terminal Extras:** [Konsole Color Schemes](https://store.kde.org/p/2385641/) · [Yakuake Graphite](https://store.kde.org/p/2385639/) · [Yakuake Moss](https://store.kde.org/p/2385640/)

### 3. Activating Terminal & Editor Extras

After installing with `./install.sh`:

- **Konsole:** Switches automatically with your Global Theme.
- **Kate / KWrite:** Select **Alistair Graphite** or **Alistair Moss** under **Settings → Color Themes**.
- **Ghostty:** Add `theme = alistair-graphite` (or `alistair-moss`) to `~/.config/ghostty/config`.
- **Kitty:** Add `include ~/.config/kitty/themes/alistair-graphite.conf` to `~/.config/kitty/kitty.conf`.
- **Alacritty:** Add `general.import = ["~/.config/alacritty/themes/alistair-graphite.toml"]` to `~/.config/alacritty/alacritty.toml`.
- **Tmux:** Add `source-file ~/.config/tmux/themes/alistair-graphite.conf` to `~/.tmux.conf`.

### Uninstall

```bash
./uninstall.sh
# Or if installed system-wide:
sudo ./uninstall.sh --system
```

---

## License & Credits

- **Alistair** is licensed under the **GNU General Public License v3.0 or later** ([LICENSE](LICENSE)).
- Companion system icons are inherited from [Papirus Icon Theme](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme) (`GPL-3.0`) and KDE's **Breeze** (`GPL-2.0+` / `LGPL-3.0+`).
