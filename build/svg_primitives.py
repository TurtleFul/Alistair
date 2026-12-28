"""QtSvg-safe 9-slice SVG primitives for KDE Plasma 6 styles and Aurorae decorations.

Every emitted SVG strictly avoids unsupported SVG filters (<filter>, <feGaussianBlur>)
and uses clean vector geometry that renders crisply at 100%, 125%, 150%, and 200% HiDPI.
"""

from __future__ import annotations

from dataclasses import dataclass


PLASMA_COLOR_STYLE = """  <defs>
    <style id="current-color-scheme" type="text/css">
      .ColorScheme-Text {{ color: {text_primary}; }}
      .ColorScheme-Background {{ color: {surface_bg}; }}
      .ColorScheme-Highlight {{ color: {accent_primary}; }}
      .ColorScheme-HighlightedText {{ color: {text_on_accent}; }}
      .ColorScheme-ViewText {{ color: {text_primary}; }}
      .ColorScheme-ViewBackground {{ color: {surface_view}; }}
      .ColorScheme-ViewHover {{ color: {accent_primary}; }}
      .ColorScheme-ViewFocus {{ color: {accent_border}; }}
      .ColorScheme-ButtonText {{ color: {text_primary}; }}
      .ColorScheme-ButtonBackground {{ color: {surface_elevated}; }}
      .ColorScheme-ButtonHover {{ color: {accent_primary}; }}
      .ColorScheme-ButtonFocus {{ color: {accent_border}; }}
      .ColorScheme-PositiveText {{ color: {semantic_positive}; }}
      .ColorScheme-NeutralText {{ color: {semantic_neutral}; }}
      .ColorScheme-NegativeText {{ color: {semantic_negative}; }}
    </style>
  </defs>"""


@dataclass(frozen=True)
class NineSliceSpec:
    """Parameters for a single 9-slice frame group inside a Plasma 6 SVG."""

    prefix: str = ""
    radius: int = 6
    border_width: int = 1
    center_size: int = 24
    margin_top: int = 6
    margin_right: int = 6
    margin_bottom: int = 6
    margin_left: int = 6
    bg_class: str = "ColorScheme-Background"
    bg_opacity: float = 1.0
    border_class: str = "ColorScheme-Text"
    border_opacity: float = 0.22
    # Edges that receive a hairline border (allows docked flush panels)
    border_top: bool = True
    border_right: bool = True
    border_bottom: bool = True
    border_left: bool = True
    # Corners that are rounded (False = 0px flush square corner)
    round_tl: bool = True
    round_tr: bool = True
    round_bl: bool = True
    round_br: bool = True
    # Optional 2px accent indicator bar on one edge (e.g., taskbar active / tabbar)
    indicator_edge: str | None = None  # "top" | "bottom" | "left" | "right"
    indicator_class: str = "ColorScheme-Highlight"
    indicator_thickness: int = 2
    include_hints: bool = True
    include_mask: bool = False
    include_shadow: bool = False
    shadow_size: int = 10


def _p(prefix: str, name: str) -> str:
    return f"{prefix}-{name}" if prefix else name


def _corner_fill_path(cx: float, cy: float, r: int, corner: str, rounded: bool) -> str:
    if not rounded or r <= 0:
        return f"M {cx},{cy} h {r} v {r} h {-r} Z"
    if corner == "topleft":
        return f"M {cx + r},{cy} A {r},{r} 0 0 0 {cx},{cy + r} L {cx + r},{cy + r} Z"
    if corner == "topright":
        return f"M {cx},{cy} L {cx},{cy + r} L {cx + r},{cy + r} A {r},{r} 0 0 0 {cx},{cy} Z"
    if corner == "bottomleft":
        return f"M {cx},{cy} L {cx + r},{cy} L {cx + r},{cy + r} A {r},{r} 0 0 1 {cx},{cy} Z"
    if corner == "bottomright":
        return f"M {cx + r},{cy} L {cx},{cy} L {cx},{cy + r} A {r},{r} 0 0 0 {cx + r},{cy} Z"
    raise ValueError(f"Unknown corner: {corner}")


def _corner_border_svg(
    cx: float,
    cy: float,
    r: int,
    bw: int,
    corner: str,
    rounded: bool,
    stroke_attrs: str,
    border_top: bool,
    border_right: bool,
    border_bottom: bool,
    border_left: bool,
) -> str:
    if bw <= 0:
        return ""
    inset = bw / 2.0
    if rounded and r > 1:
        ri = max(0.5, r - inset)
        if corner == "topleft" and (border_top or border_left):
            d = f"M {cx + r},{cy + inset} A {ri},{ri} 0 0 0 {cx + inset},{cy + r}"
            return f'\n    <path d="{d}" fill="none" {stroke_attrs}/>'
        if corner == "topright" and (border_top or border_right):
            d = f"M {cx},{cy + inset} A {ri},{ri} 0 0 1 {cx + r - inset},{cy + r}"
            return f'\n    <path d="{d}" fill="none" {stroke_attrs}/>'
        if corner == "bottomleft" and (border_bottom or border_left):
            d = f"M {cx + inset},{cy} A {ri},{ri} 0 0 0 {cx + r},{cy + r - inset}"
            return f'\n    <path d="{d}" fill="none" {stroke_attrs}/>'
        if corner == "bottomright" and (border_bottom or border_right):
            d = f"M {cx + r - inset},{cy} A {ri},{ri} 0 0 1 {cx},{cy + r - inset}"
            return f'\n    <path d="{d}" fill="none" {stroke_attrs}/>'
        return ""

    # Square corner hairlines
    parts: list[str] = []
    if corner in ("topleft", "topright") and border_top:
        parts.append(f'<line x1="{cx}" y1="{cy + inset}" x2="{cx + r}" y2="{cy + inset}" {stroke_attrs}/>')
    if corner in ("bottomleft", "bottomright") and border_bottom:
        parts.append(f'<line x1="{cx}" y1="{cy + r - inset}" x2="{cx + r}" y2="{cy + r - inset}" {stroke_attrs}/>')
    if corner in ("topleft", "bottomleft") and border_left:
        parts.append(f'<line x1="{cx + inset}" y1="{cy}" x2="{cx + inset}" y2="{cy + r}" {stroke_attrs}/>')
    if corner in ("topright", "bottomright") and border_right:
        parts.append(f'<line x1="{cx + r - inset}" y1="{cy}" x2="{cx + r - inset}" y2="{cy + r}" {stroke_attrs}/>')
    return ("\n    " + "\n    ".join(parts)) if parts else ""


def render_nine_slice_elements(
    spec: NineSliceSpec,
    ox: int,
    oy: int,
) -> tuple[list[str], int, int]:
    """Return (svg_lines, width_used, height_used) for one 9-slice block at (ox, oy)."""
    r = max(2, spec.radius)
    c = spec.center_size
    bw = spec.border_width
    pf = spec.prefix
    els: list[str] = []

    fill_attrs = f'class="{spec.bg_class}" fill="currentColor" fill-opacity="{spec.bg_opacity:.2f}"'
    border_fill_attrs = f'class="{spec.border_class}" fill="currentColor" fill-opacity="{spec.border_opacity:.2f}"'
    border_stroke_attrs = f'class="{spec.border_class}" stroke="currentColor" stroke-width="{bw}" stroke-opacity="{spec.border_opacity:.2f}"'

    # 1. Center tile
    els.append(
        f'  <rect id="{_p(pf, "center")}" x="{ox + r}" y="{oy + r}" width="{c}" height="{c}" {fill_attrs}/>'
    )

    # 2. Edges (top, bottom, left, right)
    edge_specs = [
        ("top", ox + r, oy, c, r, spec.border_top, ox + r, oy, c, bw),
        ("bottom", ox + r, oy + r + c, c, r, spec.border_bottom, ox + r, oy + r + c + r - bw, c, bw),
        ("left", ox, oy + r, r, c, spec.border_left, ox, oy + r, bw, c),
        ("right", ox + r + c, oy + r, r, c, spec.border_right, ox + r + c + r - bw, oy + r, bw, c),
    ]
    for name, x, y, w, h, has_border, bx, by, bw_w, bw_h in edge_specs:
        extras: list[str] = []
        if has_border and bw > 0:
            extras.append(f'    <rect x="{bx}" y="{by}" width="{bw_w}" height="{bw_h}" {border_fill_attrs}/>')
        if spec.indicator_edge == name:
            th = spec.indicator_thickness
            if name == "bottom":
                extras.append(f'    <rect x="{x}" y="{y + h - th}" width="{w}" height="{th}" class="{spec.indicator_class}" fill="currentColor"/>')
            elif name == "top":
                extras.append(f'    <rect x="{x}" y="{y}" width="{w}" height="{th}" class="{spec.indicator_class}" fill="currentColor"/>')
            elif name == "left":
                extras.append(f'    <rect x="{x}" y="{y}" width="{th}" height="{h}" class="{spec.indicator_class}" fill="currentColor"/>')
            elif name == "right":
                extras.append(f'    <rect x="{x + w - th}" y="{y}" width="{th}" height="{h}" class="{spec.indicator_class}" fill="currentColor"/>')
        extra_str = ("\n" + "\n".join(extras)) if extras else ""
        els.append(
            f'  <g id="{_p(pf, name)}">\n'
            f'    <rect x="{x}" y="{y}" width="{w}" height="{h}" {fill_attrs}/>{extra_str}\n'
            f'  </g>'
        )

    # 3. Four Corners
    corner_specs = [
        ("topleft", ox, oy, spec.round_tl),
        ("topright", ox + r + c, oy, spec.round_tr),
        ("bottomleft", ox, oy + r + c, spec.round_bl),
        ("bottomright", ox + r + c, oy + r + c, spec.round_br),
    ]
    for name, cx, cy, is_rounded in corner_specs:
        d = _corner_fill_path(cx, cy, r, name, is_rounded)
        b_svg = _corner_border_svg(
            cx,
            cy,
            r,
            bw,
            name,
            is_rounded,
            border_stroke_attrs,
            spec.border_top,
            spec.border_right,
            spec.border_bottom,
            spec.border_left,
        )
        els.append(
            f'  <g id="{_p(pf, name)}">\n'
            f'    <rect x="{cx}" y="{cy}" width="{r}" height="{r}" fill="none"/>\n'
            f'    <path d="{d}" {fill_attrs}/>{b_svg}\n'
            f'  </g>'
        )

    block_w = 2 * r + c
    block_h = 2 * r + c

    # 4. Hints
    if spec.include_hints:
        els.append(f'  <rect id="{_p(pf, "hint-tile-center")}" x="{ox - 8}" y="{oy}" width="4" height="4" fill="#00ff00"/>')
        els.append(f'  <rect id="{_p(pf, "hint-top-margin")}" x="{ox + r + c // 2}" y="{oy}" width="2" height="{spec.margin_top}" fill="#ff00ff"/>')
        els.append(f'  <rect id="{_p(pf, "hint-bottom-margin")}" x="{ox + r + c // 2}" y="{oy + block_h - spec.margin_bottom}" width="2" height="{spec.margin_bottom}" fill="#ff00ff"/>')
        els.append(f'  <rect id="{_p(pf, "hint-left-margin")}" x="{ox}" y="{oy + r + c // 2}" width="{spec.margin_left}" height="2" fill="#ff00ff"/>')
        els.append(f'  <rect id="{_p(pf, "hint-right-margin")}" x="{ox + block_w - spec.margin_right}" y="{oy + r + c // 2}" width="{spec.margin_right}" height="2" fill="#ff00ff"/>')

    # 5. Optional Mask 9-Slice
    cursor_x = ox + block_w
    if spec.include_mask:
        mx = cursor_x + 20
        my = oy
        mp = f"{pf}-mask" if pf else "mask"
        els.append(f'  <rect id="{mp}-center" x="{mx + r}" y="{my + r}" width="{c}" height="{c}" fill="#000000"/>')
        for name, x, y, w, h in [
            ("top", mx + r, my, c, r),
            ("bottom", mx + r, my + r + c, c, r),
            ("left", mx, my + r, r, c),
            ("right", mx + r + c, my + r, r, c),
        ]:
            els.append(f'  <rect id="{mp}-{name}" x="{x}" y="{y}" width="{w}" height="{h}" fill="#000000"/>')
        for name, cx, cy, is_rounded in [
            ("topleft", mx, my, spec.round_tl),
            ("topright", mx + r + c, my, spec.round_tr),
            ("bottomleft", mx, my + r + c, spec.round_bl),
            ("bottomright", mx + r + c, my + r + c, spec.round_br),
        ]:
            d = _corner_fill_path(cx, cy, r, name, is_rounded)
            els.append(
                f'  <g id="{mp}-{name}">\n'
                f'    <rect x="{cx}" y="{cy}" width="{r}" height="{r}" fill="none"/>\n'
                f'    <path d="{d}" fill="#000000"/>\n'
                f'  </g>'
            )
        cursor_x = mx + block_w

    # 6. Optional Matte Filter-Free Shadow 9-Slice (for Plasma popups & floating panels)
    if spec.include_shadow:
        sx = cursor_x + 24
        sy = oy
        sh = spec.shadow_size
        sp = f"{pf}-shadow" if pf else "shadow"
        # Center is empty inside shadow frame; edges hold crisp layered matte shadows (zero SVG filters!)
        els.append(f'  <rect id="{sp}-center" x="{sx + sh}" y="{sy + sh}" width="{c}" height="{c}" fill="none"/>')
        for edge, ex, ey, ew, eh, grad_x1, grad_y1, grad_x2, grad_y2 in [
            ("top", sx + sh, sy, c, sh, 0, 1, 0, 0),
            ("bottom", sx + sh, sy + sh + c, c, sh, 0, 0, 0, 1),
            ("left", sx, sy + sh, sh, c, 1, 0, 0, 0),
            ("right", sx + sh + c, sy + sh, sh, c, 0, 0, 1, 0),
        ]:
            # Two stepped translucent matte rectangles avoid gradients/filters edge seams
            inner_h = max(2, sh // 3)
            outer_h = max(4, (sh * 2) // 3)
            if edge == "top":
                els.append(
                    f'  <g id="{sp}-{edge}">\n'
                    f'    <rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" fill="none"/>\n'
                    f'    <rect x="{ex}" y="{ey + eh - outer_h}" width="{ew}" height="{outer_h}" fill="#000000" fill-opacity="0.12"/>\n'
                    f'    <rect x="{ex}" y="{ey + eh - inner_h}" width="{ew}" height="{inner_h}" fill="#000000" fill-opacity="0.22"/>\n'
                    f'  </g>'
                )
            elif edge == "bottom":
                els.append(
                    f'  <g id="{sp}-{edge}">\n'
                    f'    <rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" fill="none"/>\n'
                    f'    <rect x="{ex}" y="{ey}" width="{ew}" height="{outer_h}" fill="#000000" fill-opacity="0.16"/>\n'
                    f'    <rect x="{ex}" y="{ey}" width="{ew}" height="{inner_h}" fill="#000000" fill-opacity="0.28"/>\n'
                    f'  </g>'
                )
            elif edge == "left":
                els.append(
                    f'  <g id="{sp}-{edge}">\n'
                    f'    <rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" fill="none"/>\n'
                    f'    <rect x="{ex + ew - outer_h}" y="{ey}" width="{outer_h}" height="{eh}" fill="#000000" fill-opacity="0.12"/>\n'
                    f'    <rect x="{ex + ew - inner_h}" y="{ey}" width="{inner_h}" height="{eh}" fill="#000000" fill-opacity="0.22"/>\n'
                    f'  </g>'
                )
            else:
                els.append(
                    f'  <g id="{sp}-{edge}">\n'
                    f'    <rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" fill="none"/>\n'
                    f'    <rect x="{ex}" y="{ey}" width="{outer_h}" height="{eh}" fill="#000000" fill-opacity="0.12"/>\n'
                    f'    <rect x="{ex}" y="{ey}" width="{inner_h}" height="{eh}" fill="#000000" fill-opacity="0.22"/>\n'
                    f'  </g>'
                )
        for cname, ccx, ccy in [
            ("topleft", sx, sy),
            ("topright", sx + sh + c, sy),
            ("bottomleft", sx, sy + sh + c),
            ("bottomright", sx + sh + c, sy + sh + c),
        ]:
            els.append(
                f'  <g id="{sp}-{cname}">\n'
                f'    <rect x="{ccx}" y="{ccy}" width="{sh}" height="{sh}" fill="none"/>\n'
                f'  </g>'
            )
        els.append(f'  <rect id="{sp}-hint-top-margin" x="{sx + sh + c // 2}" y="{sy}" width="2" height="{sh}" fill="#ff00ff"/>')
        els.append(f'  <rect id="{sp}-hint-bottom-margin" x="{sx + sh + c // 2}" y="{sy + sh + c}" width="2" height="{sh}" fill="#ff00ff"/>')
        els.append(f'  <rect id="{sp}-hint-left-margin" x="{sx}" y="{sy + sh + c // 2}" width="{sh}" height="2" fill="#ff00ff"/>')
        els.append(f'  <rect id="{sp}-hint-right-margin" x="{sx + sh + c}" y="{sy + sh + c // 2}" width="{sh}" height="2" fill="#ff00ff"/>')
        cursor_x = sx + 2 * sh + c
        block_h = max(block_h, 2 * sh + c)

    return els, cursor_x - ox, block_h


def build_multi_slice_svg(
    specs: list[NineSliceSpec],
    fallback_colors: dict[str, str],
    extra_elements: list[str] | None = None,
) -> str:
    """Compile one or more 9-slice specs stacked cleanly into a single Plasma 6 SVG."""
    style_block = PLASMA_COLOR_STYLE.format(**fallback_colors)
    all_els: list[str] = []
    y = 16
    max_w = 120
    for spec in specs:
        els, w, h = render_nine_slice_elements(spec, 20, y)
        all_els.extend(els)
        max_w = max(max_w, 20 + w + 24)
        y += h + 24

    if extra_elements:
        all_els.extend(extra_elements)
        y += 40

    body = "\n".join(all_els)
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{max_w}" height="{y}" viewBox="0 0 {max_w} {y}">\n'
        f'{style_block}\n'
        f'{body}\n'
        f'</svg>\n'
    )


def build_plasma_nine_slice_svg(
    spec: NineSliceSpec,
    fallback_colors: dict[str, str],
) -> str:
    """Convenience wrapper for single-frame Plasma 6 9-slice SVGs."""
    return build_multi_slice_svg([spec], fallback_colors)
