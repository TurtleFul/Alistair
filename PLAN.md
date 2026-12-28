# Modern KDE Plasma 6 Theme — Master Plan

> **Goal:** Design, build, test, and maintain a modern, cohesive, up-to-date **KDE Plasma 6 Global Theme** with zero missing UI elements, seamless cross-app visual consistency, and a repeatable **Figma → Tokens → Build → Plasma 6 VM** workflow that stays effortless to update across future Plasma releases.

---

## Core Architecture & Design Principles

Most custom KDE themes break down over time for three reasons: they hardcode colors across dozens of manually edited SVGs, they replace entire Breeze directories without fallback (causing missing icons/widgets on Plasma updates), and they treat each KDE layer (panels, titlebars, apps) independently so corners, borders, and surfaces clash.

This project avoids all three traps with four foundational rules:

1. **Figma as the Visual & Token Source of Truth:** All colors, radii, borders, opacities, spacing, and visual mockups are designed first in Figma using **Figma Variables** and **KDE-constrained components**—allowing us to perfect the entire desktop visually before spinning up a VM.
2. **Design-to-Code Token Pipeline (`Figma → tokens.json → KDE Assets`):** Rather than manually hand-editing and re-exporting fragile SVGs from Figma (which breaks Plasma's required SVG IDs and CSS classes), we pull Figma Variables into a canonical `tokens/tokens.json` and compile clean, standards-compliant KDE assets (`.colors`, Plasma 9-slice SVGs, Aurorae SVGs/configs, GTK/Kvantum configs) via a deterministic build script.
3. **Breeze Fallback by Default:** The Plasma Style inherits from Breeze (`default` / `breeze-dark`) so we only override elements we intentionally redesign. Any new widget or icon KDE adds in Plasma 6.x automatically falls back cleanly—eliminating missing assets.
4. **Semantic Color Binding Everywhere:** Plasma SVGs use `<style id="current-color-scheme">` and `ColorScheme-*` CSS classes instead of hardcoded hex colors. The Color Scheme becomes the single source of truth across Plasma widgets, Qt/Kirigami apps, window borders, and GTK apps.

---

## Target Repository Structure

```text
kde-theme/
├── PLAN.md                        # This master plan
├── DESIGN_BRIEF.md                # Phase 0: Aesthetic direction & scope decisions
├── tokens/
│   ├── tokens.json                # Phase 2: Canonical tokens synced from Figma Variables
│   └── schema.md                  # Mapping of tokens -> KDE .colors / SVG / Aurorae / GTK
├── build/
│   ├── generate.py                # Token-driven compiler for all theme layers
│   ├── validate.py                # Contrast checker, SVG ID & metadata.json validator
│   └── templates/                 # QtSvg-safe 9-slice & icon SVG templates
├── src/                           # Hand-crafted assets (wallpaper, custom overrides, QML splash)
├── dist/                          # Compiled, ready-to-install KDE Plasma 6 packages
│   ├── color-schemes/
│   ├── plasma/desktoptheme/
│   ├── aurorae/themes/
│   ├── Kvantum/                   # Optional (if Path B selected in Phase 7)
│   ├── gtk/                       # Optional GTK/Libadwaita parity tweaks
│   └── plasma/look-and-feel/      # Final Global Theme bundle
├── vm/
│   ├── setup-vm.sh                # One-time VM provisioning + symlinks from shared folder
│   ├── reload.sh                  # Fast theme rebuild & Plasma shell reload script
│   └── open-qa-apps.sh            # Launches standardized QA suite of apps/popups/OSDs
├── docs/
│   ├── DEV_SETUP.md               # macOS UTM + Plasma 6 VM setup guide
│   └── MAINTENANCE.md             # Updating tokens & testing new Plasma 6.x releases
├── install.sh                     # End-user installer
└── uninstall.sh                   # Clean uninstaller
```

---

## Phase Overview

| Phase | Name | Primary Tools | Core Deliverable |
| :--- | :--- | :--- | :--- |
| **Phase 0** | Project Foundation & Design Brief | Markdown / Repo | `DESIGN_BRIEF.md` & repo skeleton |
| **Phase 1** | Design System & Hero Mockups in Figma | Figma (via MCP) | Structured Figma file (Variables, Component Kit, Hero Screens) |
| **Phase 2** | Figma-to-Tokens Bridge & Build Pipeline | Figma MCP + Python | `tokens.json`, generator CLI, SVG/contrast validator |
| **Phase 3** | Plasma 6 Test Environment & Live Loop | UTM + Plasma 6 VM | Working VM, shared-folder symlinks, reload & QA scripts |
| **Phase 4** | Layer 1: KDE Color Scheme | Generator + VM | `.colors` file(s) verified across Qt6/Kirigami/GTK |
| **Phase 5** | Layer 2: Plasma Style (Desktop Shell) | Generator + `plasmathemeexplorer` | Complete 9-slice Plasma 6 Style with Breeze fallback |
| **Phase 6** | Layer 3: Window Decorations | Generator + KWin | Aurorae theme (and/or Klassy preset) matching shell geometry |
| **Phase 7** | Layer 4: Application Style & GTK Parity | Breeze/Kvantum + GTK | Unified in-app styling across Qt6, Kirigami, GTK3/4, Konsole |
| **Phase 8** | Layer 5: Extras & Global Theme Bundle | Figma + `kpackagetool6` | Wallpaper, Look & Feel Global Theme, install scripts |
| **Phase 9** | Holistic QA, Maintenance Docs & Release | VM QA Suite | Verified v1.0 release packages & maintenance playbook |

---

## Detailed Phase Breakdown

---

### Phase 0: Project Foundation, Aesthetic Direction & Scope Decisions

**Objective:** Lock down the theme's visual identity, architectural trade-offs, and repository structure before opening Figma or creating files.

#### What Needs to Be Done
1. **Define the Visual Identity:**
   - Choose theme name, namespace (`org.<author>.<theme>`), and license (e.g., GPL-3.0 to stay compatible with KDE/Breeze assets).
   - Define the core aesthetic:
     - **Modes:** Dark only, Light only, or paired Dark + Light from day one?
     - **Materiality:** Frosted translucent glass (KWin blur + subtle top highlight), clean matte/solid surfaces, or soft elevated cards?
     - **Geometry:** Corner radius family (e.g., sharp `4px`, modern `8–12px`, pill-forward `16px+`), border hairline style (`1px` crisp translucent borders vs. borderless elevation), panel style (floating island vs. full-width docked).
     - **Color Mood:** Neutral charcoal/slate, warm tinted, cool Nordic/blue-gray, or high-contrast OLED dark; primary accent color strategy (fixed signature accent vs. Plasma "Accent color from wallpaper" compatibility).
2. **Lock Key Architectural Decisions:**
   - **Application Style Strategy:**
     - *Recommended (High Maintainability):* Native **Breeze QStyle** driven by our Color Scheme + subtle GTK CSS parity. Zero missing widgets, 100% Plasma 6.x forward-compatible.
     - *Optional (Maximum Custom In-App Chrome):* Add a token-generated **Kvantum** theme (planned for Phase 7 if Breeze cannot achieve the desired look).
   - **Window Decoration Strategy:** **Aurorae** (built into Plasma, zero external dependencies) vs. **Klassy** preset (extra blur/outline control, requires user to install Klassy). Default to Aurorae so the Global Theme works out-of-the-box.
   - **Icons & Cursors:** Pair with a well-maintained modern icon/cursor theme (e.g., Breeze, Papirus, Tela, Bibata) rather than maintaining thousands of custom app icons; only override select symbolic Plasma tray icons if needed.
3. **Initialize Repository:** Create the directory skeleton (`tokens/`, `build/`, `src/`, `dist/`, `vm/`, `docs/`) and `.gitignore`.

#### Expected Outcomes (Definition of Done)
- All aesthetic and scope questions are answered clearly with no ambiguity.
- Repo structure is initialized and ready to hold tokens, scripts, and build outputs.

#### Outputs & How They Serve the Project
- **Artifact:** `DESIGN_BRIEF.md` + initialized repo folders.
- **Feeds Phase 1:** Directly dictates the Figma Variable collections, palette direction, corner radii, and mockup compositions to build in Figma.
- **Serves Final Product:** Prevents mid-project scope creep and visual drift; acts as the north star when making trade-off decisions in later phases.

---

### Phase 1: Design System & Visual Mockups in Figma (No VM Needed)

**Objective:** Design the complete, cohesive look of the desktop in Figma—using strict KDE/QtSvg-compatible design constraints—so every layer feels unified before a single line of KDE theme code is written.

#### What Needs to Be Done
1. **Create a Structured Figma Design File** (built collaboratively via Figma MCP) with four dedicated pages:
   - **Page 1 — `01 Tokens & Foundations`:**
     - Create **Figma Variables** organized into clean collections:
       - `Color / Semantic`: Mapped 1:1 to KDE's 7 color sets (`Window`, `View`, `Button`, `Selection`, `Tooltip`, `Complementary`, `Header`, plus `WM` active/inactive titlebar roles and semantic status colors: `Positive`, `Neutral`, `Negative`, `Link`, `Visited`). If building Light + Dark, configure both as **Variable Modes**.
       - `Geometry & Surfaces`: Numeric variables for `radius/panel`, `radius/popup`, `radius/window`, `radius/control`, `radius/pill`, `border/width`, `spacing/panel-margin`, `opacity/panel-bg`, `opacity/popup-bg`, `opacity/hover`, `opacity/border`, `shadow/size`.
       - `Typography`: Reference scale (matching Noto Sans / Inter / system UI font) for headers, window titles, body, captions, and monospace.
     - Render visual swatches, contrast ratio labels, and elevation ladder cards on the canvas so every token can be inspected visually.
   - **Page 2 — `02 KDE Component Kit`:**
     - Design reusable Figma components bound exclusively to the Variables above, explicitly reflecting Plasma 6 component anatomy:
       - **Panel & Taskbar:** Floating/docked panel bar, active/hover/minimized/attention task indicators, clock, system tray pill.
       - **Popups & Dialogs:** Panel popup surface, tooltip, context menu, dialog card with inner border highlight.
       - **Interactive Controls:** Primary/secondary/ghost buttons, tabs, text inputs, sliders, toggles/checkboxes, scrollbars, list/view selection items.
       - **Window Chrome:** Active & inactive titlebars, window control glyphs (`Close`, `Maximize`, `Restore`, `Minimize`, `Keep Above`, `Keep Below`, `Pin to All Desktops`) in normal, hover, and pressed states.
       - **Feedback Surfaces:** Notification toast, volume/brightness OSD pill, progress/meter bar.
   - **Page 3 — `03 Hero Desktop Mockups`:**
     - Assemble 3 full-frame compositions (1920×1080 or 2560×1440) using the Component Kit to verify holistic consistency across layers:
       1. **Shell Hero:** Wallpaper + Panel + Application Launcher (Kickoff) open + System Tray / Quick Settings popup + active Notification.
       2. **App Workspace Hero:** Two overlapping windows—an **active** Dolphin/System Settings-style window (headerbar, sidebar, search input, buttons, selected list row, scrollbar) and an **inactive** secondary window (verifying focus distinction and inactive dimming).
       3. **States & Overlays Hero:** Volume OSD, context menu, tooltip, confirmation dialog, disabled controls, and positive/warning/error states.
   - **Page 4 — `04 QtSvg & Plasma Specs`:**
     - Document 9-slice anatomy annotations (`center`, `top`, `bottom`, `left`, `right`, corners, `hint-*-margin`, `mask-*` blur boundary, `shadow-*` spread) for our key surfaces.
2. **Enforce KDE / QtSvg Compatibility Rules During Design:**
   - **No SVG Gaussian blur filters on shapes:** Background blur is rendered by KWin using a solid black `mask-*` shape; Figma's `Background Blur` effect is used *only* for preview realism, while the actual blur opacity comes from our surface opacity token.
   - **Simple fills only:** Solid fills or simple linear gradients; avoid complex Figma blend modes, angular/diamond gradients, or multi-layer drop-shadow filter stacks that `QtSvg` ignores.
   - **Pixel-aligned borders:** Keep hairline borders crisp (`1px` at 1x) with explicit inner/outer stroke intent so 9-slice edges scale cleanly at 100%, 125%, 150%, and 200% HiDPI.
   - **Dynamic color discipline:** Every fill/stroke in a Plasma widget mockup must map to a semantic color token (so SVGs can use `ColorScheme-*` CSS classes instead of hardcoded hex values).
3. **Iterate Visually Until Approved:** Refine colors, contrast, spacing, and visual hierarchy right in Figma—where changes take seconds instead of rebooting desktop sessions.

#### Expected Outcomes (Definition of Done)
- All colors, radii, borders, and opacities live cleanly in Figma Variables (no detached magic numbers).
- All 3 Hero Mockups look cohesive, balanced, modern, and meet readability/contrast standards.
- Every visual element in the mockups is confirmed achievable within Plasma 6 + `QtSvg` + KWin constraints.

#### Outputs & How They Serve the Project
- **Artifacts:** Approved Figma file (Variables + Component Kit + 3 Hero Mockups) and exported PNG reference snapshots stored in `docs/design-references/`.
- **Feeds Phase 2:** Figma Variables are pulled directly via Figma MCP into `tokens/tokens.json` to drive the code generator; Component Kit geometry informs the SVG templates.
- **Serves Final Product:** Guarantees holistic harmony across every layer of the OS, serves as the visual ground truth for QA testing in Phases 4–9, and provides promotional/preview assets for the final theme release.

---

### Phase 2: Figma-to-Tokens Bridge & Build Pipeline Architecture

**Objective:** Turn the Figma design system into a deterministic, automated build pipeline so updating a color, radius, or border in Figma can rebuild the entire KDE theme consistently in one command.

#### What Needs to Be Done
1. **Extract Figma Variables into `tokens/tokens.json`:**
   - Read Variable definitions from Figma (via Figma MCP `get_variable_defs` / `use_figma`) and serialize them into `tokens/tokens.json` with explicit sections for `meta`, `modes` (`dark` / `light`), `colors` (mapped to KDE color roles), `geometry` (radii, borders, margins, titlebar metrics), `opacity`, and `shadows`.
   - Document the exact token-to-KDE mapping in `tokens/schema.md`.
2. **Design & Implement the Core Generator (`build/generate.py`):**
   - Modular compiler architecture where each KDE layer is an independent emitter reading from `tokens/tokens.json`:
     - `emit_color_scheme.py` → `dist/color-schemes/*.colors`
     - `emit_plasma_style.py` → `dist/plasma/desktoptheme/<id>/` (9-slice SVG builder + `metadata.json`)
     - `emit_aurorae.py` → `dist/aurorae/themes/<id>/` (decoration + button SVGs + `<id>rc`)
     - `emit_gtk_extras.py` → optional GTK/Konsole parity files
     - `emit_global_theme.py` → `dist/plasma/look-and-feel/<id>/`
   - Build a reusable **QtSvg-Safe 9-Slice SVG Library** (`build/svg_primitives.py`) that programmatically emits:
     - Clean `<style id="current-color-scheme">` CSS blocks with Plasma's semantic classes (`ColorScheme-Background`, `ColorScheme-Text`, `ColorScheme-Highlight`, `ColorScheme-ButtonBackground`, etc.)
     - Exact Plasma 9-slice element IDs (`center`, `top`, `bottom`, `left`, `right`, `topleft`, `topright`, `bottomleft`, `bottomright`)
     - Exact `hint-*-margin`, `hint-tile-center`, `hint-stretch-borders`, `mask-*` (for KWin blur), and `shadow-*` elements
     - Optional `.svgz` gzipped output (or clean uncompressed `.svg` during dev for readable git diffs).
3. **Build the Automated Validator (`build/validate.py`):**
   - Checks WCAG contrast ratios (AA minimum `4.5:1` for normal text, `3:1` for large text/UI controls) across all foreground/background token pairs.
   - Verifies every generated `metadata.json` conforms to Plasma 6 `KPlugin` schema (not legacy Plasma 5 `metadata.desktop`).
   - Verifies every generated Plasma/Aurorae SVG contains all required element IDs, valid XML, and zero disallowed SVG filter/style constructs that break `QtSvg`.

#### Expected Outcomes (Definition of Done)
- Running `python3 build/generate.py && python3 build/validate.py` executes cleanly in `< 2 seconds`, produces valid initial output skeletons, and catches broken IDs or low-contrast tokens automatically.
- Changing a single value in `tokens/tokens.json` propagates deterministically to every emitter.

#### Outputs & How They Serve the Project
- **Artifacts:** `tokens/tokens.json`, `tokens/schema.md`, `build/generate.py`, `build/svg_primitives.py`, `build/validate.py`.
- **Feeds Phase 3 & Phases 4–8:** Every subsequent layer simply plugs its emitter into this pipeline and gets instant validation and one-command builds.
- **Serves Final Product:** Makes the theme genuinely maintainable long-term—adding a new color variant (e.g., Light mode, OLED mode, alternative accent) or updating a corner radius across the entire OS takes seconds with zero risk of forgetting one component.

---

### Phase 3: Plasma 6 Test Environment & Fast-Iteration Workflow

**Objective:** Set up a frictionless, reproducible KDE Plasma 6 test environment on macOS where edits on the host appear in the live Plasma desktop within seconds.

#### What Needs to Be Done
1. **Provision a Plasma 6 VM on macOS:**
   - Use **UTM** (native Apple Silicon virtualization, free) with **Fedora KDE Spin (ARM64)** or **KDE Neon (ARM64)**—Fedora KDE Spin has rock-solid ARM64 support and ships current Plasma 6 releases.
   - Enable 3D/GPU acceleration (VirtIO GPU) or clean software compositing, configure a standard resolution (e.g., `1920×1080` + HiDPI test profile), and share `/Users/afe/Documents/Private/kde-theme` into the VM via UTM's VirtioFS shared directory (e.g., mounted at `~/kde-theme`).
2. **Create One-Time VM Setup Script (`vm/setup-vm.sh`):**
   - Installs dev & inspection tools: `plasma-sdk` (`plasmathemeexplorer`, `lookandfeelexplorer`, `cuttlefish`), `kpackagetool6`, `qt6-qttools`, `inkscape` (optional visual inspection), and sample GTK3/GTK4 test apps (e.g., `gtk3-demo` / `gtk4-widget-factory`).
   - Creates symlinks from `~/kde-theme/dist/...` straight into `~/.local/share/color-schemes/`, `~/.local/share/plasma/desktoptheme/`, `~/.local/share/aurorae/themes/`, and `~/.local/share/plasma/look-and-feel/` so no manual file copying is ever needed.
3. **Create Fast-Reload & QA Harness Scripts:**
   - `vm/reload.sh`: Clears Plasma's SVG/icon cache (`~/.cache/plasma_theme_*.kcache`), reapplies the color scheme/Plasma style/KWin decoration via `plasma-apply-colorscheme`, `plasma-apply-desktoptheme`, and `qdbus6 org.kde.KWin /KWin reconfigure`, and reloads `plasmashell` cleanly when needed.
   - `vm/open-qa-apps.sh`: Opens a reproducible layout of test surfaces (Dolphin, System Settings, Kate, `plasmathemeexplorer`, a GTK app, and triggers a test notification via `notify-send` + an OSD) so every phase can be visually checked against the Phase 1 Figma Hero Mockups in seconds.
4. **Document the Setup (`docs/DEV_SETUP.md`):** Step-by-step guide so the VM can be recreated or updated cleanly at any time.

#### Expected Outcomes (Definition of Done)
- Host edits in `/Users/afe/Documents/Private/kde-theme` are immediately visible inside the Plasma 6 VM.
- Running `./vm/reload.sh` reflects a token/SVG change on the live Plasma 6 desktop in under 5 seconds.
- `plasmathemeexplorer` opens and previews symlinked local themes without errors.

#### Outputs & How They Serve the Project
- **Artifacts:** Running Plasma 6 VM, `vm/setup-vm.sh`, `vm/reload.sh`, `vm/open-qa-apps.sh`, `docs/DEV_SETUP.md`.
- **Feeds Phases 4–9:** Provides the rapid edit → build → validate → inspect feedback loop required for every implementation phase.
- **Serves Final Product:** Serves as the permanent regression-testing bench whenever KDE ships Plasma 6.x point releases.

---

### Phase 4: Layer 1 — KDE Color Scheme (`.colors`)

**Objective:** Implement the foundational color layer so every KDE/Qt/Kirigami app, Plasma widget, and GTK app adopts the exact palette defined in Figma.

#### What Needs to Be Done
1. **Complete `build/emit_color_scheme.py`:**
   - Emit all required Plasma 6 INI groups from `tokens/tokens.json`:
     - `[General]` (`Name`, `ColorScheme`, `shadeSortColumn`)
     - `[Colors:Window]`, `[Colors:View]`, `[Colors:Button]`, `[Colors:Selection]`, `[Colors:Tooltip]`, `[Colors:Complementary]`
     - `[Colors:Header]` and `[Colors:Header][Inactive]` (critical in Plasma 6 for modern unified titlebar + toolbar headers!)
     - `[WM]` (`activeBackground`, `activeForeground`, `inactiveBackground`, `inactiveForeground`, `activeBlend`, `inactiveBlend`)
     - `[ColorEffects:Disabled]` and `[ColorEffects:Inactive]` (fine-tuned so inactive windows subtly recede without becoming muddy or unreadable).
   - Ensure every color group defines `BackgroundNormal`, `BackgroundAlternate`, `ForegroundNormal`, `ForegroundInactive`, `ForegroundActive`, `ForegroundLink`, `ForegroundVisited`, `ForegroundNegative`, `ForegroundNeutral`, `ForegroundPositive`, `DecorationFocus`, and `DecorationHover`.
   - If building Dark + Light modes, emit both `<ThemeName>Dark.colors` and `<ThemeName>Light.colors`.
2. **Validate & Test Live in VM:**
   - Run `build/validate.py` to verify all contrast ratios pass WCAG AA.
   - Apply via `plasma-apply-colorscheme` and inspect Dolphin, System Settings, Discover, Kate, Konsole, and GTK apps.
   - Verify active vs. inactive window transitions, hover/focus outlines, alternating list rows, disabled buttons, and semantic error/warning/success banners.
   - Compare directly against the Phase 1 Figma **App Workspace Hero** mockup; adjust tokens in Figma → re-sync `tokens.json` if real-world rendering reveals any harshness or low contrast.

#### Expected Outcomes (Definition of Done)
- Color scheme installs cleanly and appears in **System Settings → Colors & Themes → Colors**.
- Zero illegible text, broken hover states, or jarring inactive-window artifacts across Qt6, Kirigami, and GTK apps.
- Matches the Figma palette and contrast spec.

#### Outputs & How They Serve the Project
- **Artifacts:** `dist/color-schemes/<ThemeName>.colors` (plus Light/Dark variants if applicable) and contrast audit pass.
- **Feeds Phase 5 & Phase 6:** Plasma Style SVGs (Phase 5) pull their fills and text colors directly from this Color Scheme via `ColorScheme-*` CSS classes; Window Decorations (Phase 6) consume the `[WM]` active/inactive colors.
- **Serves Final Product:** Delivers immediate system-wide visual cohesion across all applications and can even be used standalone by users who prefer default Breeze geometry with our palette.

---

### Phase 5: Layer 2 — Plasma Style (Desktop Shell Theme)

**Objective:** Build the custom Plasma 6 Desktop Theme (panels, popups, dialogs, widgets, taskbar, sliders, buttons, tooltips) using token-generated 9-slice SVGs with Breeze fallback so nothing is ever missing.

#### What Needs to Be Done
1. **Configure Plasma 6 Package Metadata (`metadata.json` & `plasmarc`):**
   - Author valid Plasma 6 `metadata.json` (`KPackageStructure: "Plasma/Theme"`, `X-Plasma-API: "6.0"`).
   - Explicitly declare **Breeze fallback** (`fallback-theme` / `inherits=breeze-dark` or `default` in `metadata.json` under `X-Plasma-Fallback-Theme` / `plasmarc` `[Settings]`) and enable adaptive transparency + KWin blur (`[ContrastEffect]` tuned for clean frosted glass readability without washing out text).
2. **Implement Core Plasma Style SVGs Incrementally** (via `build/emit_plasma_style.py`):
   - **Batch A — Primary Surfaces & Blur Masks:**
     - `widgets/panel-background.svg` (floating + docked panel surfaces, `mask-*` blur region, crisp hairline border, `hint-*-margin` spacing, `shadow-*`).
     - `dialogs/background.svg` (popups, Kickoff launcher, system tray flyouts, notifications, OSDs).
     - `widgets/tooltip.svg` & `widgets/background.svg` (desktop widget cards).
     - `opaque/widgets/panel-background.svg` & `opaque/dialogs/background.svg` (clean non-transparent fallbacks when compositing or blur is turned off).
   - **Batch B — Shell Navigation & Taskbar Feedback:**
     - `widgets/tasks.svg` (normal, hover, focus/active, minimized, attention/demands-attention states — crisp indicator bars or pills matching Figma).
     - `widgets/listitem.svg` & `widgets/viewitem.svg` (menu & list hover/selection highlights).
     - `widgets/tabbar.svg` (tab active indicator & hover states inside popups).
   - **Batch C — Interactive Widget Controls:**
     - `widgets/button.svg`, `widgets/lineedit.svg`, `widgets/slider.svg`, `widgets/scrollbar.svg`, `widgets/checkmarks.svg`, `widgets/frame.svg`, `widgets/bar_meter_horizontal.svg`, `widgets/bar_meter_vertical.svg`, `widgets/busywidget.svg`.
   - **Batch D — Selective Symbolic Polish (Minimal):**
     - Only override `icons/` SVGs if an icon clashes with our geometry; otherwise rely on Breeze fallback so every system tray app (Bluetooth, Network, Audio, KDE Connect, Power, Notifications, third-party trays) stays 100% present and updated.
3. **Verify Every SVG in `plasmathemeexplorer` & Live Desktop:**
   - Inspect every overridden SVG in `plasmathemeexplorer` to catch stretched corners, misaligned 1px borders, clipped shadows, or broken blur masks.
   - Test floating panel + docked panel on all 4 screen edges (bottom, top, left, right).
   - Test with Desktop Effects Blur **ON** and **OFF** (`opaque/` fallback).
   - Compare live screenshots against the Phase 1 Figma **Shell Hero** and **States & Overlays Hero** mockups.

#### Expected Outcomes (Definition of Done)
- Plasma Style appears in **System Settings → Colors & Themes → Plasma Style** and applies cleanly with zero console errors or missing graphics.
- All 9-slice corners remain sharp and proportional at any widget size and at HiDPI scaling (`100%`, `125%`, `150%`, `200%`).
- Switching accent colors or color schemes dynamically recolors the Plasma Style seamlessly.

#### Outputs & How They Serve the Project
- **Artifacts:** `dist/plasma/desktoptheme/<theme-id>/` (`metadata.json`, `plasmarc`, validated SVGs).
- **Feeds Phase 6:** Finalizes the real-world rendered radii, border opacity, and surface look that Window Decorations must mirror pixel-for-pixel.
- **Serves Final Product:** Establishes the signature identity of the entire KDE Plasma desktop shell while staying future-proof via Breeze fallback.

---

### Phase 6: Layer 3 — Window Decorations (Titlebars & Borders)

**Objective:** Create window frames and titlebar controls that share the exact same corner radius, hairline border, shadow softness, and button iconography as the Plasma Style.

#### What Needs to Be Done
1. **Build the Aurorae Window Decoration Emitter (`build/emit_aurorae.py`):**
   - Generate `metadata.json` (`KPackageStructure: "KWin/Aurorae"`).
   - Generate `<theme-id>rc` configuring exact metrics from `tokens.json`:
     - Titlebar height, top/bottom/left/right border sizes, title alignment, button spacing, padding, active/inactive opacity, and maximized border suppression.
   - Generate `decoration.svg` with exact Aurorae 9-slice groups:
     - `decoration-*` (active window frame + top rounded corners + crisp 1px border + soft shadow)
     - `decoration-inactive-*` (subtle inactive recession matching `[Colors:Header][Inactive]`)
     - `decoration-maximized-*` (square corners, zero outer shadow/border so maximized windows sit flush against screen edges)
     - Optional `decoration-opaque-*` for non-composited fallback.
   - Generate crisp, unified titlebar button SVGs with all required states (`active`, `hover`, `pressed`, `inactive`, `deactivated`):
     - `close.svg`, `maximize.svg`, `restore.svg`, `minimize.svg`, `keepabove.svg`, `keepbelow.svg`, `alldesktops.svg`, `help.svg`, `shade.svg`.
2. **Test Window Edge Cases in VM:**
   - Active vs. inactive focus switching; clicking, hovering, and pressing every titlebar button.
   - Maximized, half-tiled, quarter-tiled, and floating windows.
   - HiDPI scaling (`125%`, `150%`, `200%`) to confirm zero blurry icons or 1px border seams.
   - Seamless transition between titlebar (`[Colors:Header]`) and application toolbars (Dolphin, System Settings, Kate).
   - *(Optional)* If KWin blur or advanced border effects are desired beyond Aurorae's limits, document or generate a companion **Klassy** preset while keeping Aurorae as the zero-dependency default.

#### Expected Outcomes (Definition of Done)
- Window decoration installs cleanly under **System Settings → Colors & Themes → Window Decorations**.
- Titlebars merge seamlessly into Qt/Kirigami app headers with matching corner radius, border stroke, and active/inactive contrast.
- All window states (floating, tiled, maximized, inactive, HiDPI) render cleanly without graphical glitches.

#### Outputs & How They Serve the Project
- **Artifacts:** `dist/aurorae/themes/<theme-id>/` (`metadata.json`, `<theme-id>rc`, `decoration.svg`, button SVGs).
- **Feeds Phase 7:** Establishes the outer frame geometry and header color continuity for in-app controls.
- **Serves Final Product:** Eliminates the mismatch between panels and windows—giving every application window the same bespoke design language as the desktop shell.

---

### Phase 7: Layer 4 — Application Style & Cross-Toolkit Cohesion

**Objective:** Ensure the *inside* of applications (Qt6, Kirigami, GTK3, GTK4/Libadwaita, Flatpaks, and terminal apps) looks completely consistent with the Plasma shell and window decorations—without creating an unmaintainable maintenance burden.

#### What Needs to Be Done
1. **Audit Native Breeze QStyle + Our Color Scheme in VM:**
   - Test a broad set of real apps: Dolphin, System Settings, Discover, Kate, Konsole, Okular, Gwenview, plus GTK3/GTK4 apps.
   - Compare screenshots side-by-side with the Phase 1 Figma **App Workspace Hero** mockup.
2. **Choose & Execute Application Style Path:**
   - **Path A — Breeze-Native + GTK Parity (Recommended Default):**
     - Keep Plasma's native **Breeze** QStyle for Qt6/Kirigami (zero missing controls, native animations, automatic Plasma 6.x updates).
     - Tune Breeze application settings (e.g., frame borders, focus highlights, headerbar blending) and verify KDE's `kde-gtk-config` syncs colors cleanly to GTK3/GTK4.
     - Add an optional, minimal, token-generated `gtk-3.0/gtk.css` & `gtk-4.0/gtk.css` snippet (matching corner radii, accent colors, and border opacity) that layers cleanly on top of Breeze-GTK without breaking Libadwaita apps.
   - **Path B — Token-Generated Kvantum Theme (Only if Figma design requires bespoke in-app chrome like translucent app sidebars or heavily custom controls):**
     - Implement `build/emit_kvantum.py` to generate `<ThemeName>.svg` + `<ThemeName>.kvconfig` from `tokens.json`.
     - Thoroughly test tricky Qt widgets (spinboxes, comboboxes, toolbars, dock widgets, KTextEditor, menus, tab bars, progress bars) to guarantee zero broken controls.
3. **Developer & Everyday App Harmony (Optional Polish):**
   - Generate a matching **Konsole** `.colorscheme` from `tokens.json` (matching background surface, foreground contrast, and harmonious ANSI 16-color palette).

#### Expected Outcomes (Definition of Done)
- Native KDE/Qt6, Kirigami, and GTK3/GTK4 apps visually belong to the exact same design system.
- No invisible buttons, broken checkboxes, clashing scrollbars, or unreadable dialogs in any tested toolkit.

#### Outputs & How They Serve the Project
- **Artifacts:** Verified Application Style specification (`Breeze` default or `dist/Kvantum/<ThemeName>/`), optional `dist/gtk/` parity CSS, optional `dist/konsole/<ThemeName>.colorscheme`.
- **Feeds Phase 8:** Finalizes the exact Application Style setting referenced in the Global Theme's `contents/defaults`.
- **Serves Final Product:** Solves the single biggest annoyance in Linux theming—making *actual apps you work in all day* look just as cohesive as the empty desktop.

---

### Phase 8: Layer 5 — Polish, Extras & Global Theme (Look & Feel) Packaging

**Objective:** Package every individual layer, plus wallpaper and optional splash screen, into a single, one-click Plasma 6 **Global Theme** with clean installation tooling.

#### What Needs to Be Done
1. **Design & Export Matching Wallpaper(s):**
   - Create a signature wallpaper in Figma (abstract, architectural, or subtle gradient/mesh tailored to our exact palette and panel contrast) and export at 4K/5K (`3840×2160` / `5120×2880`) in lossless PNG or high-quality WebP.
   - If supporting Light + Dark, create a dynamic Plasma 6 Wallpaper package (`images/` + `images_dark/` + `metadata.json`) that automatically switches with Light/Dark mode.
2. **Optional Extras (Keep Lightweight & Maintainable):**
   - **Splash Screen:** Minimal, fast Plasma 6 QML splash (`contents/splash/Splash.qml`) using our background color, subtle logo/spinner, and smooth fade-in.
   - **Icon & Cursor Recommendations:** Explicitly configure well-maintained defaults (e.g., Breeze / Papirus / Bibata) in `contents/defaults` and document them clearly so users get a complete look with zero missing app icons.
3. **Assemble the Global Theme (`build/emit_global_theme.py`):**
   - Generate `dist/plasma/look-and-feel/org.<author>.<theme>/`:
     - `metadata.json` (`KPackageStructure: "Plasma/LookAndFeel"`, Plasma 6 compliant).
     - `contents/defaults` wiring together:
       - `[kdeglobals][General] ColorScheme=`
       - `[kdeglobals][KDE] widgetStyle=`
       - `[kdeglobals][Icons] Theme=`
       - `[plasmarc][Theme] name=`
       - `[kwinrc][org.kde.kdecoration2] library=org.kde.kwin.aurorae`, `theme=`
       - `[Wallpaper] Image=`
       - `[KSplash] Theme=`
     - High-resolution preview images (`contents/previews/fullscreenpreview.jpg`, `contents/previews/preview.png`) captured directly from our live Plasma 6 VM.
4. **Create End-User Installers & Package Validation:**
   - Write `install.sh` (supports `--dark`, `--light`, `--all`, `--local` `~/.local/share` vs. `--system` `/usr/share`, and validates Plasma 6 via `kpackagetool6`) and `uninstall.sh`.
   - Validate all packages using `kpackagetool6 --type ... --install` in a clean VM user account to verify there are no missing files or hidden local dependencies.

#### Expected Outcomes (Definition of Done)
- Installing on a fresh Plasma 6 user profile and selecting the Global Theme in **System Settings → Colors & Themes → Global Theme** transforms the entire desktop in one click.
- Uninstalling restores Breeze cleanly with zero leftover breakage.

#### Outputs & How They Serve the Project
- **Artifacts:** `dist/plasma/look-and-feel/org.<author>.<theme>/`, wallpaper package, optional splash QML, `install.sh`, `uninstall.sh`.
- **Feeds Phase 9:** Produces the complete release candidate ready for holistic QA.
- **Serves Final Product:** This is the flagship deliverable—a true holistic KDE Plasma 6 Global Theme ready for daily use and community distribution.

---

### Phase 9: Holistic QA, Maintenance Playbook & Release

**Objective:** Stress-test the entire theme across real-world edge cases, lock in a repeatable upgrade workflow for future Plasma releases, and prepare clean v1.0 release bundles.

#### What Needs to Be Done
1. **Run the Full Holistic QA Matrix in the VM:**
   - **Side-by-Side Figma Diff:** Capture screenshots of the live desktop matching all 3 Phase 1 Figma Hero Mockups and verify color, spacing, border, and shadow fidelity.
   - **Display & Layout Edge Cases:**
     - Scaling: `100%`, `125%`, `150%`, `200%`
     - Panel positions: Bottom, Top, Left, Right; Floating vs. Docked; Auto-hide
     - Compositing/Blur: ON vs. OFF (`opaque/` fallback check)
     - Modes: Dark, Light (if built), and Plasma "Accent color from wallpaper" override test
   - **App & State Sweep:**
     - Native KDE apps (Dolphin, System Settings, Discover, Kate, Konsole, Gwenview, Spectacle)
     - Third-party apps (Firefox/Chromium, GTK3/GTK4, Flatpak app, Electron app)
     - All interactive states: default, hover, active/pressed, keyboard focus ring, disabled, selected (active & inactive window), positive/neutral/negative alerts.
2. **Write the Maintenance & Upgrade Playbook (`docs/MAINTENANCE.md`):**
   - Document the exact workflow for:
     - Updating a design token in Figma → syncing `tokens/tokens.json` → running `generate.py` + `validate.py` → verifying in VM.
     - Checking compatibility when KDE ships a new Plasma 6.x release (verifying Breeze fallback additions, `metadata.json` fields, and KWin/Aurorae changes).
     - Adding new color variants (e.g., a new accent or high-contrast variant) by adding a mode in `tokens/tokens.json`.
3. **Prepare v1.0 Release Packaging:**
   - Write a clear `README.md` with live VM screenshots, features, installation instructions, recommended icon/cursor pairings, and customization notes.
   - Package clean release tarballs (individual component packages + Global Theme bundle) ready for GitHub Releases and/or [store.kde.org](https://store.kde.org).

#### Expected Outcomes (Definition of Done)
- Every item in the QA Matrix passes with zero visual regressions or missing elements.
- `README.md` and `docs/MAINTENANCE.md` are complete and verified.
- Clean v1.0 release artifacts are built, tested on a fresh profile, and ready to use or share.

#### Outputs & How They Serve the Project
- **Artifacts:** Tested v1.0 release packages, `README.md`, `docs/MAINTENANCE.md`, QA sign-off checklist.
- **Serves Final Product:** Guarantees long-term quality, easy maintenance across future KDE Plasma releases, and a polished experience whether kept personal or published publicly.

---

## Next Immediate Step

We are ready to start **Phase 0 (Design Brief & Scope Decisions)**. Once we lock down:
1. Your preferred **aesthetic direction** (dark, light, or both; glass/blur vs. matte/solid; sharp vs. rounded; color vibe & accent),
2. Your preferred **Application Style path** (Breeze-native + GTK parity vs. Kvantum), and
3. A **working name** for the theme,

we will create `DESIGN_BRIEF.md`, scaffold the repo, and jump straight into **Phase 1: building the design system & hero mockups directly in Figma**.
