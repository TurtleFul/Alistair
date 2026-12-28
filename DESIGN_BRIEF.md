# Alistair — KDE Plasma 6 Theme Design Brief

> **Working Title:** Alistair (`org.alistair.theme` / `alistair-dark`)  
> **Target Platform:** KDE Plasma 6.x (Qt6 / Kirigami / KWin / GTK3 & GTK4 parity)  
> **License:** GPL-3.0-or-later (compatible with KDE/Breeze fallback & tooling)  
> **Status:** Palette Locked — Phase 1.2–1.4 (Figma Variables, Component Kit & Hero Mockups)

---

## 1. Visual Identity & Aesthetic Goals

**Alistair** is a modern, matte dark desktop theme built for long-session readability and holistic OS consistency. It draws inspiration from **Nordic**, **Dracula**, and **Everforest**, while elevating the purple-highlighted dark desktop concept seen in **Nobara KDE** into a fully intentional, cohesive design system—eliminating the harsh flats, mismatched components, and missing assets common in community KDE themes.

### Core Aesthetic Pillars
- **Primary Mode:** Dark theme first. All Figma Variables and `tokens.json` schemas will be structured with multi-mode support so a **Light** variant can be added cleanly later without rebuilding templates.
- **Materiality:** **Subtle matte surfaces** (Nordic/Dracula/Everforest feel). No heavy frosted glass, blur gimmicks, or high-transparency panels—surfaces remain solid, calm, and consistent across all hardware and compositor settings.
- **High, Disciplined Contrast:** Dark does *not* mean muddy or washed out.
  - Primary body text target: **≥ 7:1** (WCAG AAA) against View & Window surfaces.
  - Secondary/muted text & UI controls: **≥ 4.5:1** (WCAG AA) minimum.
  - Clear, intentional luminance steps separating Base (`View`), Chrome (`Window` / Sidebar), Elevated (`Header` / Popups / Panel), and `Inactive` window states.
- **Minimal Rounding:** Crisp, modern, understated corner radii—never bubbly or overly pill-shaped.

---

## 2. Locked Color System (Two Official Flavors)

After side-by-side palette exploration in Figma (`Phase 1.1` & `Phase 1.1b`), we locked **two matte dark flavors** that share identical geometry, surface hierarchy, and Plasma 6 / Aurorae component structure:

1. **Primary Flagship — Alistair Graphite (Purple):** Cast-free neutral matte charcoal (`#141417` → `#27272E`) with refined amethyst purple (`#A680F7` / `#885AE8` / `#3C2E5C`) as the primary highlight, paired with forest green positive (`#6EB684`), warm wheat warning (`#E4C37C`), and muted coral negative (`#E06B75`).
2. **Official Flavor — Alistair Moss (Deep Forest & Wheat):** Warm earthy matte moss charcoal (`#151816` → `#282E2A`) dropping purple completely in favor of a grounded, deeper matte pine-green primary (`#66A36D` / `#3A6942` / `#243628`), paired with warm wheat (`#DEC078`), pine-teal links (`#76B2AA`), and warm coral (`#DC7070`).

### Unselected & Body Text Contrast Lock
Both flavors use brightened unselected/secondary text (`#C8C4D4` on Graphite, `#C6CFC4` on Moss — **~8.6–8.7:1 WCAG AAA** against View) and crisp primary text (`#F4F3F8` / `#F2F1EA` — **12.5–13.7:1 AAA**) so unselected sidebar items, file names, and metadata remain effortlessly readable during long sessions.

---

## 3. Geometry, Borders & Surface Separation

### Minimal Rounding Scale (Initial Targets for Figma Variables)
| Token | Target Value | Applied To |
| :--- | :--- | :--- |
| `radius/none` | `0px` | Docked panel outer edges, maximized windows |
| `radius/xs` | `3px` | Checkboxes, small badges, scrollbar thumbs, progress bars |
| `radius/sm` | `4px` | Buttons, inputs, list/view selection items, taskbar items, titlebar button hover |
| `radius/md` | `6px` | Windows (floating/tiled), popups, dialogs, tooltips, floating panel, cards |

### Surface Separation — Hybrid Strategy
- **Outer Boundaries (`1px` Crisp Hairlines):** Windows, popups, dialogs, docked/floating panels, text inputs, buttons, and keyboard focus rings use crisp `1px` borders for unmistakable structural definition.
- **Internal App Hierarchy (Tonal Steps):** Inside applications (e.g., Dolphin sidebar vs. main file view vs. headerbar), surfaces separate cleanly via disciplined brightness steps rather than heavy interior gridlines.

---

## 4. Shell & Window Chrome Direction

### Panel Layout
- **Both Docked & Floating Supported:**
  - **Primary Focus — Docked Full-Width Panel** (similar to the Nobara reference): Flush edges, crisp `1px` top border, clean spacing, refined purple active-window indicator bar/pill, clear hover/attention states.
  - **Secondary — Floating Panel (Plasma 6 Default):** Clean `6px` rounded corners, crisp `1px` full perimeter border, and subtle matte drop shadow.

- **Window Titlebar Controls (Aurorae):**
  - **Style:** Refined minimal geometric line icons (`Close`, `Maximize`, `Restore`, `Minimize`, `Keep Above`, `Keep Below`, `All Desktops`, `Help`, `Application Menu`).
  - **Symmetric Left/Right Layout Support:** Equal left/right titlebar edge padding (`8px` both sides), centered titles, and symmetric `24×22` button hitboxes with `4px` uniform rounded-square hover states so swapping Min/Max/Close to the left side (macOS-style) or right side works seamlessly.
  - **Interaction:** Subtle `4px` rounded-square hover & pressed surface highlights matching the rest of the theme's minimal-rounding geometry (muted coral tint on Close hover/press).
- **Titlebar & Header Continuity:** `[WM]` active/inactive titlebar colors match `[Colors:Header]` so titlebars seamlessly blend into Dolphin, System Settings, and Kate toolbars.
- **Brand Mark / Logo (Locked):** **Horns & Hex Ring** (`src/logo/alistair-logo.svg`, `alistair-logo-moss.svg`, `alistair-logo-symbolic.svg`) — sweeping minotaur horns over a minimal geometric brow with the angular wheat nose ring beneath. Uses Plasma `ColorScheme-Highlight` + `ColorScheme-NeutralText` CSS classes so it auto-adapts between Graphite (Purple + Wheat) and Moss (Deep Pine + Wheat) on the Kickoff Launcher.
- **Plasma Sliders (`widgets/slider.svg`):** Matte dark groove (`surface.elevated`), clean accent fill (`accent.primary`), and a **clean borderless matte circle handle** (no outer white/accent outline ring), subtly brightening on hover and shifting to accent when pressed/dragged.
- **Panel & Launcher ToolButtons (`widgets/button.svg`):** Subtle `4px` rounded-square background highlight on hover/press so footer actions (`Sleep`, `Restart`, `Shut Down`) and icon buttons give clear interactive feedback.

---

## 5. Technical & Maintainability Decisions

| KDE Layer | Chosen Approach | Rationale |
| :--- | :--- | :--- |
| **Color Scheme** | Token-generated `.colors` (all 7 sets + `Header` + `WM` + `Inactive/Disabled` effects) | Single source of truth across Qt6, Kirigami, Plasma SVGs, and GTK. |
| **Plasma Style** | Token-generated QtSvg-safe 9-slice SVGs + **Breeze Dark fallback** | Zero missing icons or broken widgets when KDE ships Plasma 6.x updates. |
| **Window Decorations** | **Aurorae** (`decoration.svg` + button SVGs + `rc`) | Built directly into KWin with zero third-party dependencies. |
| **Application Style** | **Breeze-native** QStyle + `kde-gtk-config` GTK3/GTK4 parity | Maximum maintainability, zero broken Qt6/Kirigami widgets, native performance. |
| **Effects / Blur** | Matte opaque-first (no glass/blur dependency) | Cleaner readability, crisp contrast, consistent across all GPUs/compositors. |
| **Icons & Cursors** | **Papirus-Dark** (`papirus-icon-theme`, GPL-3.0) declared as recommended/default dependency (paired with `papirus-folders`: `violet` for Graphite, `green` for Moss); `breeze-dark` automatic fallback if absent | Clean modern flat icons with massive app coverage and zero licensing issues (GPL-3.0 compatible, referenced as dependency). |
| **Extras** | Matching Konsole `.colorscheme`, custom matte minimalist wallpaper, optional lightweight QML splash | Completes the holistic desktop feel with minimal maintenance overhead. |

---

## 6. Reference Notes (From Nobara KDE Screenshot)

What worked in the reference:
- Dark matte panel and dark file-manager canvas with purple folder/selection highlights gives strong visual identity without neon overload.
- Clean docked bottom panel with high-contrast white/light-gray text and system tray icons.

What Alistair will improve over the reference:
1. **Thoughtful surface ladder** instead of overly harsh near-black vs. flat dark gray jumps.
2. **Consistent minimal rounding (`4px`–`6px`) and crisp `1px` outer borders** across panels, popups, windows, and inputs.
3. **Cohesive window decorations** with refined minimal icons and rounded-square hover states that match Plasma widgets.
4. **Full semantic accent harmony** (purple primary + forest green positive + wheat warning/neutral + balanced coral negative) rather than purple bolted onto default Breeze.
5. **Unified cross-app polish** across Plasma shell, Qt/Kirigami apps, GTK apps, and Konsole.
