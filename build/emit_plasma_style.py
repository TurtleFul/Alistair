"""Phase 5 Emitter: Complete KDE Plasma 6 Desktop Theme (`dist/plasma/desktoptheme/alistair/`).

Generates a full, cohesive set of QtSvg-safe 9-slice and widget SVGs bound to
`<style id="current-color-scheme">` semantic CSS classes so a single Plasma Style
automatically adapts across Alistair Graphite, Alistair Moss, and user accent tweaks,
while falling back cleanly to `breeze-dark` for un-overridden elements.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from svg_primitives import (
    PLASMA_COLOR_STYLE,
    NineSliceSpec,
    build_multi_slice_svg,
    build_plasma_nine_slice_svg,
)


def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _emit_slider_svg(fallback_colors: dict[str, str], r_xs: int) -> str:
    """Plasma 6 widgets/slider.svg — Matte groove + clean BORDERLESS circular handle."""
    specs = [
        NineSliceSpec(
            prefix="groove",
            radius=r_xs,
            border_width=0,
            center_size=12,
            margin_top=2,
            margin_right=2,
            margin_bottom=2,
            margin_left=2,
            bg_class="ColorScheme-ButtonBackground",
            bg_opacity=1.0,
            include_hints=True,
        ),
        NineSliceSpec(
            prefix="groove-highlight",
            radius=r_xs,
            border_width=0,
            center_size=12,
            margin_top=2,
            margin_right=2,
            margin_bottom=2,
            margin_left=2,
            bg_class="ColorScheme-Highlight",
            bg_opacity=1.0,
            include_hints=True,
        ),
    ]

    # Clean borderless solid matte circle handles (zero outer white/accent ring!)
    handles: list[str] = []
    hy = 136
    handle_defs = [
        ("horizontal-slider-handle", 20, "ColorScheme-Text", 0.94, 7.0),
        ("horizontal-slider-hover", 56, "ColorScheme-Text", 1.00, 7.5),
        ("horizontal-slider-focus", 92, "ColorScheme-Highlight", 1.00, 7.5),
        ("vertical-slider-handle", 128, "ColorScheme-Text", 0.94, 7.0),
        ("vertical-slider-hover", 164, "ColorScheme-Text", 1.00, 7.5),
        ("vertical-slider-focus", 200, "ColorScheme-Highlight", 1.00, 7.5),
    ]
    for hid, hx, cls, opacity, radius in handle_defs:
        handles.append(
            f'  <g id="{hid}">\n'
            f'    <rect x="{hx}" y="{hy}" width="22" height="22" fill="none"/>\n'
            f'    <circle cx="{hx + 11}" cy="{hy + 11}" r="{radius:.1f}" class="{cls}" fill="currentColor" fill-opacity="{opacity:.2f}"/>\n'
            f'  </g>'
        )

    # Subtle shadow element expected by Plasma slider
    for sid, sx in [("horizontal-slider-shadow", 236), ("vertical-slider-shadow", 272)]:
        handles.append(
            f'  <g id="{sid}">\n'
            f'    <rect x="{sx}" y="{hy}" width="22" height="22" fill="none"/>\n'
            f'    <circle cx="{sx + 11}" cy="{hy + 12}" r="7.5" fill="#000000" fill-opacity="0.28"/>\n'
            f'  </g>'
        )

    handles.append('  <rect id="hint-tile-center" x="4" y="4" width="4" height="4" fill="#00ff00"/>')
    return build_multi_slice_svg(specs, fallback_colors, extra_elements=handles)


def _emit_checkmarks_svg(fallback_colors: dict[str, str], r_xs: int) -> str:
    """Plasma 6 widgets/checkmarks.svg — Crisp 3px checkbox & matte radio glyph."""
    style = PLASMA_COLOR_STYLE.format(**fallback_colors)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="96" height="48" viewBox="0 0 96 48">
{style}
  <g id="checkbox">
    <rect x="8" y="8" width="16" height="16" rx="{r_xs}" class="ColorScheme-Highlight" fill="currentColor"/>
    <path d="M11.5 16.2L14.5 19.2L20.8 12.6" fill="none" class="ColorScheme-HighlightedText" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g id="radiobutton">
    <rect x="40" y="8" width="16" height="16" fill="none"/>
    <circle cx="48" cy="16" r="4.5" class="ColorScheme-Highlight" fill="currentColor"/>
  </g>
</svg>
"""


def _emit_busywidget_svg(fallback_colors: dict[str, str]) -> str:
    """Plasma 6 widgets/busywidget.svg — Minimal matte loading arc."""
    style = PLASMA_COLOR_STYLE.format(**fallback_colors)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
{style}
  <g id="busywidget">
    <rect x="0" y="0" width="64" height="64" fill="none"/>
    <circle cx="32" cy="32" r="24" fill="none" class="ColorScheme-Text" stroke="currentColor" stroke-opacity="0.16" stroke-width="4"/>
    <path d="M32 8 A24 24 0 0 1 56 32" fill="none" class="ColorScheme-Highlight" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>
  </g>
</svg>
"""


def _emit_start_icon_svg(fallback_colors: dict[str, str]) -> str:
    """Emit Plasma 6 `icons/start.svg` with all standard Kickoff element IDs.

    Because Kickoff resolves `start-here-kde` / `start-here-kde-symbolic` / `start-here`
    from the active Plasma Desktop Theme, defining 16px, 22px, and 32px icon groups here
    ensures our Horns & Hex Ring emblem persists automatically across Global Theme switches
    and dynamically shifts color between Graphite (Amethyst + Wheat) and Moss (Pine + Wheat).
    """
    specs = [
        ("start-here-kde", 32, 0, 0),
        ("22-22-start-here-kde", 22, 40, 0),
        ("16-16-start-here-kde", 16, 70, 0),
        ("start-here-kde-symbolic", 32, 0, 40),
        ("22-22-start-here-kde-symbolic", 22, 40, 40),
        ("16-16-start-here-kde-symbolic", 16, 70, 40),
        ("start-here", 32, 0, 80),
        ("22-22-start-here", 22, 40, 80),
        ("16-16-start-here", 16, 70, 80),
    ]
    groups: list[str] = []
    for elem_id, size, ox, oy in specs:
        pad = 2.0 if size >= 22 else 1.0
        scale = (size - 2.0 * pad) / 48.0
        groups.append(
            f'  <g id="{elem_id}" transform="translate({ox},{oy})">\n'
            f'    <rect x="0" y="0" width="{size}" height="{size}" fill="none"/>\n'
            f'    <g transform="translate({pad:.2f},{pad:.2f}) scale({scale:.6f})">\n'
            f'      <path class="ColorScheme-ButtonHover" fill="currentColor" '
            f'd="M11 8C8 15 10.5 22 17 24.5L24 22L31 24.5C37.5 22 40 15 37 8C35.5 14 32 17.5 24 17.5C16 17.5 12.5 14 11 8Z"/>\n'
            f'      <path class="ColorScheme-ButtonHover" fill="currentColor" fill-opacity="0.86" '
            f'd="M16 25.5L24 23L32 25.5L29 31.5H19L16 25.5Z"/>\n'
            f'      <path class="ColorScheme-NeutralText" fill="none" stroke="currentColor" '
            f'stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" '
            f'd="M18.5 31.5L16.5 36.5L20 40.5H28L31.5 36.5L29.5 31.5"/>\n'
            f'    </g>\n'
            f'  </g>'
        )
    style = PLASMA_COLOR_STYLE.format(**fallback_colors)
    body = "\n".join(groups)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="96" height="120" viewBox="0 0 96 120">
{style}
{body}
</svg>
"""


def emit_plasma_style(tokens: dict[str, Any], dist_dir: Path, repo_root: Path) -> list[Path]:
    """Emit the complete Alistair Plasma 6 Desktop Theme package."""
    meta = tokens["meta"]
    geo = tokens["geometry"]
    primary = tokens["flavors"][meta["primaryFlavor"]]["colors"]
    theme_dir = dist_dir / "plasma" / "desktoptheme" / meta["id"]
    written: list[Path] = []

    r_xs = geo["radius"]["xs"]
    r_sm = geo["radius"]["sm"]
    r_md = geo["radius"]["md"]
    bw = geo["border"]["hairline"]

    # 1. Plasma 6 metadata.json
    metadata = {
        "KPackageStructure": "Plasma/Theme",
        "KPlugin": {
            "Authors": [{"Name": meta["author"]}],
            "Category": "Plasma Themes",
            "Description": "Modern dark matte Plasma 6 desktop theme with minimal 4-6px rounding, crisp 1px outer hairlines, borderless sliders, and Breeze Dark fallback.",
            "Id": meta["id"],
            "License": meta["license"],
            "Name": meta["name"],
            "Version": meta["version"],
        },
        "X-Plasma-API": "6.0",
    }
    written.append(_write(theme_dir / "metadata.json", json.dumps(metadata, indent=2) + "\n"))

    # 2. plasmarc (Breeze Dark fallback + opaque-first matte config)
    plasmarc = "\n".join(
        [
            "[Settings]",
            f"fallback-theme={meta['fallbackPlasmaTheme']}",
            "",
            "[ContrastEffect]",
            "enabled=false",
            "contrast=1.0",
            "intensity=1.0",
            "saturation=1.0",
            "",
            "[AdaptiveTransparency]",
            "enabled=false",
            "",
        ]
    )
    written.append(_write(theme_dir / "plasmarc", plasmarc))

    fallback_colors = {
        "text_primary": primary["text"]["primary"],
        "text_on_accent": primary["text"]["onAccent"],
        "surface_bg": primary["surface"]["window"],
        "surface_view": primary["surface"]["view"],
        "surface_elevated": primary["surface"]["elevated"],
        "accent_primary": primary["accent"]["primary"],
        "accent_border": primary["accent"]["border"],
        "semantic_positive": primary["semantic"]["positive"],
        "semantic_neutral": primary["semantic"]["neutral"],
        "semantic_negative": primary["semantic"]["negative"],
    }

    # 3. Dialogs & Popup Surfaces (6px corners, 1px crisp outer hairline, matte shadow, mask)
    dialog_spec = NineSliceSpec(
        radius=r_md,
        border_width=bw,
        margin_top=10,
        margin_right=10,
        margin_bottom=10,
        margin_left=10,
        bg_class="ColorScheme-Background",
        bg_opacity=0.98,
        border_opacity=0.22,
        include_mask=True,
        include_shadow=True,
        shadow_size=12,
    )
    written.append(_write(theme_dir / "dialogs/background.svg", build_plasma_nine_slice_svg(dialog_spec, fallback_colors)))

    opaque_dialog_spec = NineSliceSpec(
        radius=r_md,
        border_width=bw,
        margin_top=10,
        margin_right=10,
        margin_bottom=10,
        margin_left=10,
        bg_class="ColorScheme-Background",
        bg_opacity=1.0,
        border_opacity=0.24,
        include_mask=True,
        include_shadow=False,
    )
    written.append(_write(theme_dir / "opaque/dialogs/background.svg", build_plasma_nine_slice_svg(opaque_dialog_spec, fallback_colors)))

    # 4. Panel Background — supports BOTH Floating (6px full perimeter) AND Docked (flush 0px screen edge + crisp 1px inner hairline)
    def panel_specs(bg_opacity: float, with_shadow: bool) -> list[NineSliceSpec]:
        return [
            # Default / Floating panel (6px radius all corners + 1px perimeter border)
            NineSliceSpec(
                prefix="",
                radius=r_md,
                border_width=bw,
                margin_top=4,
                margin_right=8,
                margin_bottom=4,
                margin_left=8,
                bg_opacity=bg_opacity,
                border_opacity=0.24,
                include_mask=True,
                include_shadow=with_shadow,
                shadow_size=10,
            ),
            # Docked Bottom ("south"): flush bottom/left/right, crisp 1px top border
            NineSliceSpec(
                prefix="south",
                radius=r_md,
                border_width=bw,
                margin_top=4,
                margin_right=8,
                margin_bottom=4,
                margin_left=8,
                bg_opacity=bg_opacity,
                border_opacity=0.24,
                border_top=True,
                border_right=False,
                border_bottom=False,
                border_left=False,
                round_tl=False,
                round_tr=False,
                round_bl=False,
                round_br=False,
                include_mask=True,
            ),
            # Docked Top ("north"): flush top/left/right, crisp 1px bottom border
            NineSliceSpec(
                prefix="north",
                radius=r_md,
                border_width=bw,
                margin_top=4,
                margin_right=8,
                margin_bottom=4,
                margin_left=8,
                bg_opacity=bg_opacity,
                border_opacity=0.24,
                border_top=False,
                border_right=False,
                border_bottom=True,
                border_left=False,
                round_tl=False,
                round_tr=False,
                round_bl=False,
                round_br=False,
                include_mask=True,
            ),
            # Docked Left ("west"): crisp 1px right border
            NineSliceSpec(
                prefix="west",
                radius=r_md,
                border_width=bw,
                margin_top=8,
                margin_right=4,
                margin_bottom=8,
                margin_left=4,
                bg_opacity=bg_opacity,
                border_opacity=0.24,
                border_top=False,
                border_right=True,
                border_bottom=False,
                border_left=False,
                round_tl=False,
                round_tr=False,
                round_bl=False,
                round_br=False,
                include_mask=True,
            ),
            # Docked Right ("east"): crisp 1px left border
            NineSliceSpec(
                prefix="east",
                radius=r_md,
                border_width=bw,
                margin_top=8,
                margin_right=4,
                margin_bottom=8,
                margin_left=4,
                bg_opacity=bg_opacity,
                border_opacity=0.24,
                border_top=False,
                border_right=False,
                border_bottom=False,
                border_left=True,
                round_tl=False,
                round_tr=False,
                round_bl=False,
                round_br=False,
                include_mask=True,
            ),
        ]

    written.append(_write(theme_dir / "widgets/panel-background.svg", build_multi_slice_svg(panel_specs(0.99, True), fallback_colors)))
    written.append(_write(theme_dir / "opaque/widgets/panel-background.svg", build_multi_slice_svg(panel_specs(1.0, False), fallback_colors)))

    # 5. Desktop Widget Card & Tooltips
    widget_bg = NineSliceSpec(
        radius=r_md,
        border_width=bw,
        margin_top=10,
        margin_right=10,
        margin_bottom=10,
        margin_left=10,
        bg_opacity=0.96,
        border_opacity=0.20,
        include_mask=True,
        include_shadow=True,
        shadow_size=10,
    )
    written.append(_write(theme_dir / "widgets/background.svg", build_plasma_nine_slice_svg(widget_bg, fallback_colors)))

    tooltip_spec = NineSliceSpec(
        radius=r_sm,
        border_width=bw,
        margin_top=6,
        margin_right=8,
        margin_bottom=6,
        margin_left=8,
        bg_opacity=0.98,
        border_opacity=0.24,
        include_mask=True,
        include_shadow=True,
        shadow_size=8,
    )
    written.append(_write(theme_dir / "widgets/tooltip.svg", build_plasma_nine_slice_svg(tooltip_spec, fallback_colors)))
    written.append(
        _write(
            theme_dir / "opaque/widgets/tooltip.svg",
            build_plasma_nine_slice_svg(
                NineSliceSpec(
                    radius=r_sm,
                    border_width=bw,
                    margin_top=6,
                    margin_right=8,
                    margin_bottom=6,
                    margin_left=8,
                    bg_opacity=1.0,
                    border_opacity=0.24,
                    include_mask=True,
                ),
                fallback_colors,
            ),
        )
    )

    # 6. Taskbar Items (widgets/tasks.svg) — Refined matte highlight + crisp 2px edge-aware accent bar
    task_specs = [
        NineSliceSpec(prefix="normal", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Text", bg_opacity=0.04, border_opacity=0.10),
        NineSliceSpec(prefix="hover", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Text", bg_opacity=0.10, border_opacity=0.20),
        NineSliceSpec(prefix="focus", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Highlight", bg_opacity=0.18, border_class="ColorScheme-Highlight", border_opacity=0.45, indicator_edge="bottom", indicator_class="ColorScheme-Highlight"),
        NineSliceSpec(prefix="south-focus", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Highlight", bg_opacity=0.18, border_class="ColorScheme-Highlight", border_opacity=0.45, indicator_edge="bottom", indicator_class="ColorScheme-Highlight"),
        NineSliceSpec(prefix="north-focus", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Highlight", bg_opacity=0.18, border_class="ColorScheme-Highlight", border_opacity=0.45, indicator_edge="top", indicator_class="ColorScheme-Highlight"),
        NineSliceSpec(prefix="west-focus", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Highlight", bg_opacity=0.18, border_class="ColorScheme-Highlight", border_opacity=0.45, indicator_edge="left", indicator_class="ColorScheme-Highlight"),
        NineSliceSpec(prefix="east-focus", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Highlight", bg_opacity=0.18, border_class="ColorScheme-Highlight", border_opacity=0.45, indicator_edge="right", indicator_class="ColorScheme-Highlight"),
        NineSliceSpec(prefix="minimized", radius=r_sm, border_width=0, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Text", bg_opacity=0.02),
        NineSliceSpec(prefix="attention", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-NeutralText", bg_opacity=0.18, border_class="ColorScheme-NeutralText", border_opacity=0.65, indicator_edge="bottom", indicator_class="ColorScheme-NeutralText"),
    ]
    written.append(_write(theme_dir / "widgets/tasks.svg", build_multi_slice_svg(task_specs, fallback_colors)))

    # 7. Plasma Push Buttons & Toolbuttons (widgets/button.svg)
    button_specs = [
        NineSliceSpec(prefix="normal", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=10, margin_right=10, bg_class="ColorScheme-ButtonBackground", bg_opacity=1.0, border_opacity=0.20),
        NineSliceSpec(prefix="hover", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=10, margin_right=10, bg_class="ColorScheme-ButtonBackground", bg_opacity=1.0, border_class="ColorScheme-Highlight", border_opacity=0.65),
        NineSliceSpec(prefix="pressed", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=10, margin_right=10, bg_class="ColorScheme-Highlight", bg_opacity=0.28, border_class="ColorScheme-Highlight", border_opacity=0.90),
        NineSliceSpec(prefix="focus", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=10, margin_right=10, bg_class="ColorScheme-ButtonBackground", bg_opacity=1.0, border_class="ColorScheme-ButtonFocus", border_opacity=1.0),
        NineSliceSpec(prefix="toolbutton-hover", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=8, margin_right=8, bg_class="ColorScheme-Text", bg_opacity=0.10, border_opacity=0.22),
        NineSliceSpec(prefix="toolbutton-pressed", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=8, margin_right=8, bg_class="ColorScheme-Highlight", bg_opacity=0.26, border_class="ColorScheme-Highlight", border_opacity=0.75),
    ]
    written.append(_write(theme_dir / "widgets/button.svg", build_multi_slice_svg(button_specs, fallback_colors)))

    # 8. Text Input Fields (widgets/lineedit.svg)
    lineedit_specs = [
        NineSliceSpec(prefix="base", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=8, margin_right=8, bg_class="ColorScheme-ViewBackground", bg_opacity=1.0, border_opacity=0.22),
        NineSliceSpec(prefix="hover", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=8, margin_right=8, bg_class="ColorScheme-ViewBackground", bg_opacity=1.0, border_class="ColorScheme-Highlight", border_opacity=0.55),
        NineSliceSpec(prefix="focus", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=8, margin_right=8, bg_class="ColorScheme-ViewBackground", bg_opacity=1.0, border_class="ColorScheme-Highlight", border_opacity=1.0),
    ]
    written.append(_write(theme_dir / "widgets/lineedit.svg", build_multi_slice_svg(lineedit_specs, fallback_colors)))

    # 9. TabBar Indicators (widgets/tabbar.svg)
    tabbar_specs = [
        NineSliceSpec(prefix="north-active-tab", radius=r_xs, border_width=0, margin_top=6, margin_bottom=6, margin_left=10, margin_right=10, bg_class="ColorScheme-ButtonBackground", bg_opacity=0.85, indicator_edge="bottom", indicator_class="ColorScheme-Highlight"),
        NineSliceSpec(prefix="south-active-tab", radius=r_xs, border_width=0, margin_top=6, margin_bottom=6, margin_left=10, margin_right=10, bg_class="ColorScheme-ButtonBackground", bg_opacity=0.85, indicator_edge="top", indicator_class="ColorScheme-Highlight"),
        NineSliceSpec(prefix="west-active-tab", radius=r_xs, border_width=0, margin_top=6, margin_bottom=6, margin_left=10, margin_right=10, bg_class="ColorScheme-ButtonBackground", bg_opacity=0.85, indicator_edge="right", indicator_class="ColorScheme-Highlight"),
        NineSliceSpec(prefix="east-active-tab", radius=r_xs, border_width=0, margin_top=6, margin_bottom=6, margin_left=10, margin_right=10, bg_class="ColorScheme-ButtonBackground", bg_opacity=0.85, indicator_edge="left", indicator_class="ColorScheme-Highlight"),
    ]
    written.append(_write(theme_dir / "widgets/tabbar.svg", build_multi_slice_svg(tabbar_specs, fallback_colors)))

    # 10. List & View Items (widgets/listitem.svg, widgets/viewitem.svg, widgets/frame.svg)
    listitem_specs = [
        NineSliceSpec(prefix="normal", radius=r_sm, border_width=0, margin_top=5, margin_bottom=5, margin_left=8, margin_right=8, bg_class="ColorScheme-Background", bg_opacity=0.0),
        NineSliceSpec(prefix="section", radius=r_sm, border_width=0, margin_top=4, margin_bottom=4, margin_left=8, margin_right=8, bg_class="ColorScheme-Text", bg_opacity=0.05),
        NineSliceSpec(prefix="hover", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=8, margin_right=8, bg_class="ColorScheme-Text", bg_opacity=0.09, border_opacity=0.16),
        NineSliceSpec(prefix="pressed", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=8, margin_right=8, bg_class="ColorScheme-Highlight", bg_opacity=0.25, border_class="ColorScheme-Highlight", border_opacity=0.65),
        NineSliceSpec(prefix="selected", radius=r_sm, border_width=bw, margin_top=5, margin_bottom=5, margin_left=8, margin_right=8, bg_class="ColorScheme-Highlight", bg_opacity=0.24, border_class="ColorScheme-Highlight", border_opacity=0.65),
    ]
    written.append(_write(theme_dir / "widgets/listitem.svg", build_multi_slice_svg(listitem_specs, fallback_colors)))

    viewitem_specs = [
        NineSliceSpec(prefix="normal", radius=r_sm, border_width=0, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Background", bg_opacity=0.0),
        NineSliceSpec(prefix="hover", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Text", bg_opacity=0.09, border_opacity=0.16),
        NineSliceSpec(prefix="selected", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Highlight", bg_opacity=0.24, border_class="ColorScheme-Highlight", border_opacity=0.65),
        NineSliceSpec(prefix="selected+hover", radius=r_sm, border_width=bw, margin_top=4, margin_bottom=4, margin_left=6, margin_right=6, bg_class="ColorScheme-Highlight", bg_opacity=0.32, border_class="ColorScheme-Highlight", border_opacity=0.85),
    ]
    written.append(_write(theme_dir / "widgets/viewitem.svg", build_multi_slice_svg(viewitem_specs, fallback_colors)))

    frame_specs = [
        NineSliceSpec(prefix="plain", radius=r_sm, border_width=bw, margin_top=6, margin_bottom=6, margin_left=6, margin_right=6, bg_class="ColorScheme-Background", bg_opacity=0.0, border_opacity=0.18),
        NineSliceSpec(prefix="raised", radius=r_sm, border_width=bw, margin_top=6, margin_bottom=6, margin_left=6, margin_right=6, bg_class="ColorScheme-ButtonBackground", bg_opacity=0.55, border_opacity=0.22),
        NineSliceSpec(prefix="sunken", radius=r_sm, border_width=bw, margin_top=6, margin_bottom=6, margin_left=6, margin_right=6, bg_class="ColorScheme-ViewBackground", bg_opacity=0.85, border_opacity=0.16),
    ]
    written.append(_write(theme_dir / "widgets/frame.svg", build_multi_slice_svg(frame_specs, fallback_colors)))

    # 11. Scrollbars (widgets/scrollbar.svg)
    scrollbar_specs = [
        NineSliceSpec(prefix="background-vertical", radius=r_xs, border_width=0, center_size=12, margin_top=2, margin_bottom=2, margin_left=2, margin_right=2, bg_class="ColorScheme-Background", bg_opacity=0.0),
        NineSliceSpec(prefix="background-horizontal", radius=r_xs, border_width=0, center_size=12, margin_top=2, margin_bottom=2, margin_left=2, margin_right=2, bg_class="ColorScheme-Background", bg_opacity=0.0),
        NineSliceSpec(prefix="slider", radius=r_xs, border_width=0, center_size=12, margin_top=2, margin_bottom=2, margin_left=2, margin_right=2, bg_class="ColorScheme-Text", bg_opacity=0.26),
        NineSliceSpec(prefix="mouseover-slider", radius=r_xs, border_width=0, center_size=12, margin_top=2, margin_bottom=2, margin_left=2, margin_right=2, bg_class="ColorScheme-Highlight", bg_opacity=0.82),
        NineSliceSpec(prefix="sunken-slider", radius=r_xs, border_width=0, center_size=12, margin_top=2, margin_bottom=2, margin_left=2, margin_right=2, bg_class="ColorScheme-Highlight", bg_opacity=1.0),
    ]
    written.append(
        _write(
            theme_dir / "widgets/scrollbar.svg",
            build_multi_slice_svg(
                scrollbar_specs,
                fallback_colors,
                extra_elements=['  <rect id="hint-scrollbar-size" x="4" y="4" width="10" height="10" fill="#00ff00"/>'],
            ),
        )
    )

    # 12. Progress / Volume OSD Bar Meters
    meter_specs = [
        NineSliceSpec(prefix="bar-inactive", radius=r_xs, border_width=0, center_size=12, margin_top=2, margin_bottom=2, margin_left=2, margin_right=2, bg_class="ColorScheme-ButtonBackground", bg_opacity=1.0),
        NineSliceSpec(prefix="bar-active", radius=r_xs, border_width=0, center_size=12, margin_top=2, margin_bottom=2, margin_left=2, margin_right=2, bg_class="ColorScheme-Highlight", bg_opacity=1.0),
    ]
    meter_svg = build_multi_slice_svg(meter_specs, fallback_colors)
    written.append(_write(theme_dir / "widgets/bar_meter_horizontal.svg", meter_svg))
    written.append(_write(theme_dir / "widgets/bar_meter_vertical.svg", meter_svg))

    # 13. Borderless Slider, Checkmarks & Busy Spinner
    written.append(_write(theme_dir / "widgets/slider.svg", _emit_slider_svg(fallback_colors, r_xs)))
    written.append(_write(theme_dir / "widgets/checkmarks.svg", _emit_checkmarks_svg(fallback_colors, r_xs)))
    written.append(_write(theme_dir / "widgets/busywidget.svg", _emit_busywidget_svg(fallback_colors)))

    # 14. Alistair Kickoff Brand Mark (Horns & Hex Ring dynamic ColorScheme SVG with all Kickoff IDs)
    written.append(_write(theme_dir / "icons/start.svg", _emit_start_icon_svg(fallback_colors)))

    return written
