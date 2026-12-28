# Alistair Token Schema & KDE Plasma 6 Mapping

`tokens/tokens.json` is the **single source of truth** for the entire Alistair KDE Plasma 6 theme family (`Alistair Graphite` primary flagship + `Alistair Moss` official flavor, with room for future Light or custom flavors).

Every build target — `.colors` files, Plasma Style 9-slice SVGs, Aurorae window decorations, Konsole color schemes, GTK parity CSS, and the local HTML Design Studio (`docs/preview/index.html`) — compiles deterministically from this file via `python3 build/generate.py`.

---

## 1. Color Token → KDE Plasma 6 Mapping

### Surface Tokens
| Token Path | Figma Variable | KDE `.colors` Mapping | Plasma Style CSS Class |
| :--- | :--- | :--- | :--- |
| `surface.panel` | `surface/panel` | `[Colors:Complementary] BackgroundNormal` | `.ColorScheme-ComplementaryBackground` / Panel BG |
| `surface.header` | `surface/header` | `[Colors:Header] BackgroundNormal`, `[WM] activeBackground` | `.ColorScheme-HeaderBackground` |
| `surface.headerInactive` | `surface/header-inactive` | `[Colors:Header][Inactive] BackgroundNormal`, `[WM] inactiveBackground` | Inactive Header / WM |
| `surface.window` | `surface/window` | `[Colors:Window] BackgroundNormal` | `.ColorScheme-Background` |
| `surface.windowAlt` | `surface/window-alt` | `[Colors:Window] BackgroundAlternate` | — |
| `surface.view` | `surface/view` | `[Colors:View] BackgroundNormal` | `.ColorScheme-ViewBackground` |
| `surface.viewAlt` | `surface/view-alt` | `[Colors:View] BackgroundAlternate` | — |
| `surface.elevated` | `surface/elevated` | `[Colors:Button] BackgroundNormal` | `.ColorScheme-ButtonBackground` |
| `surface.hover` | `surface/hover` | `[Colors:Button] BackgroundAlternate` | Button / Control Hover |
| `surface.tooltip` | `surface/tooltip` | `[Colors:Tooltip] BackgroundNormal` | Tooltip surface |

### Border & Text Tokens
| Token Path | Figma Variable | KDE `.colors` Mapping | Plasma Style CSS Class |
| :--- | :--- | :--- | :--- |
| `border.outer` | `border/outer` | Window/Popup/Panel `1px` outer border | `.ColorScheme-Text` @ calibrated stroke opacity or subtle border |
| `border.subtle` | `border/subtle` | Internal hairline dividers & input borders | Subtle SVG hairline |
| `text.primary` | `text/primary` | `ForegroundNormal` (Window, View, Button, Header, Tooltip) | `.ColorScheme-Text` |
| `text.secondary` | `text/secondary` | `ForegroundInactive` (brightened ~`8.7:1 AAA` for effortless reading) | `.ColorScheme-ViewText` muted |
| `text.disabled` | `text/disabled` | Disabled & caption foreground | Inactive / Disabled |
| `text.onAccent` | `text/on-accent` | `[Colors:Selection] ForegroundNormal` on solid accent | `.ColorScheme-HighlightedText` |

### Accent & Semantic Tokens
| Token Path | Figma Variable | KDE `.colors` Mapping | Plasma Style CSS Class |
| :--- | :--- | :--- | :--- |
| `accent.primary` | `accent/primary` | `ForegroundActive`, `DecorationHover`, Accent / Folder Tint | `.ColorScheme-Highlight` |
| `accent.solid` | `accent/solid` | `[Colors:Selection] BackgroundNormal` (high-contrast solid) | `.ColorScheme-Highlight` (solid fills) |
| `accent.surface` | `accent/surface` | `[Colors:Selection] BackgroundAlternate` / Soft tinted selection | Active list/task surface |
| `accent.border` | `accent/border` | `DecorationFocus` across all color sets | Focus rings & active borders |
| `semantic.positive` | `semantic/positive` | `ForegroundPositive` across all color sets | `.ColorScheme-PositiveText` |
| `semantic.neutral` | `semantic/neutral` | `ForegroundNeutral` across all color sets | `.ColorScheme-NeutralText` |
| `semantic.negative` | `semantic/negative` | `ForegroundNegative` across all color sets | `.ColorScheme-NegativeText` |
| `semantic.link` | `semantic/link` | `ForegroundLink` across all color sets | `.ColorScheme-Link` |
| `semantic.visited` | `semantic/visited` | `ForegroundVisited` across all color sets | `.ColorScheme-VisitedLink` |

---

## 2. Geometry Tokens → KDE Assets

| Token Path | Value | Where It Compiles |
| :--- | :--- | :--- |
| `geometry.radius.none` | `0px` | Docked panel outer edges, maximized Aurorae frames |
| `geometry.radius.xs` | `3px` | Checkboxes, scrollbars, progress/meter tracks |
| `geometry.radius.sm` | `4px` | Buttons, inputs, taskbar items, titlebar button hover squares |
| `geometry.radius.md` | `6px` | Floating windows (Aurorae), Plasma popups, dialogs, tooltips, floating panel |
| `geometry.border.hairline` | `1px` | Crisp `1px` outer border on windows, popups, panels, and focused controls |
| `geometry.chrome.panelHeight` | `38px` | Default docked/floating panel height target |
| `geometry.chrome.titlebarHeight` | `32px` | Aurorae `TitleHeight` in `alistairrc` |

---

## 3. Automated Validation Gates (`build/validate.py`)

Every build is checked against these automated rules:
1. **WCAG AAA Primary Text:** `text.primary` on `surface.view`, `surface.window`, `surface.header`, and `surface.panel` must be **≥ 10.0:1**.
2. **WCAG AAA Unselected / Secondary Text:** `text.secondary` on `surface.view` and `surface.window` must be **≥ 7.0:1**.
3. **WCAG AA Interactive Accent:** `text.onAccent` on `accent.solid` must be **≥ 4.5:1**, and `text.primary` on `accent.surface` must be **≥ 7.0:1**.
4. **Plasma 6 Package Compliance:** Every `metadata.json` uses valid Plasma 6 `KPlugin` + `KPackageStructure` keys (zero legacy Plasma 5 `.desktop` files).
5. **QtSvg Safety:** Generated Plasma & Aurorae SVGs contain all required 9-slice element IDs, valid XML, `<style id="current-color-scheme">` where required, and **zero unsupported SVG `<filter>` / `<feGaussianBlur>` nodes** that break Qt's SVG renderer.
