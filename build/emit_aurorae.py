"""Phase 6 Emitter: Symmetric KWin Aurorae Window Decorations.

Generates flavor-matched Aurorae themes (`alistair-graphite` and `alistair-moss`)
directly from `tokens/tokens.json` so window frames and titlebars match `[Colors:Header]`
pixel-for-pixel with 6px rounded corners, crisp 1px outer hairlines, flush 0px maximized
edges, and symmetric Left/Right titlebar button support across all 9 standard KWin buttons.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _hex_to_rgb_csv(hex_color: str) -> str:
    h = hex_color.lstrip("#")
    return f"{int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)}"


def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _aurorae_frame_group(
    prefix: str,
    ox: int,
    oy: int,
    bg_hex: str,
    border_hex: str,
    radius: int,
    title_total_h: int,
    pad_l: int,
    pad_r: int,
    pad_t: int,
    pad_b: int,
    bw: int,
    shadow_scale: float,
    maximized: bool,
) -> tuple[list[str], int, int]:
    """Emit one complete 9-slice Aurorae decoration group (`prefix-*`).

    Every corner (`*-topleft`, `*-topright`, `*-bottomleft`, `*-bottomright`) and edge
    (`*-top`, `*-bottom`, `*-left`, `*-right`) shares identical padding and 6-layer
    concentric rounded-shadow coordinates so seams align to 0.0px with zero notches.
    """
    c_w = 40
    c_h = 40
    r = 0 if maximized else radius
    pl = 0 if maximized else pad_l
    pr = 0 if maximized else pad_r
    pt = 0 if maximized else pad_t
    pb = 0 if maximized else pad_b
    b = 0 if maximized else bw

    lw = max(8, pl + b + r)
    rw = max(8, pr + b + r)
    th = pt + title_total_h
    # Subtle 3px rounded bottom corners with 2px bottom border (3 - 3/sqrt(2) = 0.88px < 1px border,
    # so the square Wayland client surface sits 100% inside the curve with zero corner bleed!)
    b_bot = 0 if maximized else max(2, b + 1)
    r_bot = 0 if maximized else 3
    bh = max(8, pb + b_bot + r_bot)

    total_w = lw + c_w + rw
    total_h = th + c_h + bh

    # 6 smooth concentric matte drop-shadow rings (dl, dr, dt, db, alpha).
    # CRITICAL for Qt6 QSvgRenderer::boundsOnElement(): the outermost layer MUST reach
    # the exact full padding (dl == pl, dr == pr, dt == pt, db == pb) because Qt6 ignores
    # `fill="none"` placeholder rects when calculating element bounds!
    shadow_layers: list[tuple[int, int, int, int, float]] = []
    if not maximized and shadow_scale > 0.0:
        raw_layers = (
            (pl, pr, pt, pb, 0.018),
            (max(1, pl - 2), max(1, pr - 2), max(1, pt - 2), max(1, pb - 3), 0.028),
            (max(1, pl - 4), max(1, pr - 4), max(1, pt - 3), max(1, pb - 6), 0.040),
            (max(1, pl - 6), max(1, pr - 6), max(1, pt - 5), max(1, pb - 9), 0.055),
            (max(1, pl - 9), max(1, pr - 9), max(1, pt - 6), max(1, pb - 12), 0.075),
            (1, 1, 1, 2, 0.095),
        )
        for dl, dr, dt, db, base_a in raw_layers:
            shadow_layers.append((min(dl, pl), min(dr, pr), min(dt, pt), min(db, pb), base_a * shadow_scale))

    els: list[str] = []

    # 1. Center (opaque backdrop matching header)
    els.append(f'  <rect id="{prefix}-center" x="{ox + lw}" y="{oy + th}" width="{c_w}" height="{c_h}" fill="{bg_hex}"/>')

    # 2. Top Edge
    top_sh = "".join(
        f'\n    <rect x="{ox + lw}" y="{oy + pt - dt}" width="{c_w}" height="{dt}" fill="#000000" fill-opacity="{a:.3f}"/>'
        for _, _, dt, _, a in shadow_layers
        if dt > 0
    )
    top_border = f'\n    <rect x="{ox + lw}" y="{oy + pt}" width="{c_w}" height="{b}" fill="{border_hex}"/>' if b > 0 else ""
    els.append(
        f'  <g id="{prefix}-top">\n'
        f'    <rect x="{ox + lw}" y="{oy}" width="{c_w}" height="{th}" fill="none"/>'
        f'{top_sh}\n'
        f'    <rect x="{ox + lw}" y="{oy + pt}" width="{c_w}" height="{title_total_h}" fill="{bg_hex}"/>'
        f'{top_border}\n'
        f'  </g>'
    )

    # 3. Top-Left Corner (pure FILLED paths only — zero `stroke` so Qt6 boundsOnElement
    #    never pads the slice by 0.5px and creates a 1px seam line along the tile edge!)
    tl_w_inner = lw - pl
    tl_sh_parts: list[str] = []
    for dl, _, dt, _, a in shadow_layers:
        rx, ry = r + dl, r + dt
        sx = ox + pl - dl
        sy = oy + pt - dt
        d = (
            f'M {sx},{oy + th} '
            f'L {sx},{sy + ry} '
            f'A {rx},{ry} 0 0 1 {sx + rx},{sy} '
            f'L {ox + lw},{sy} '
            f'L {ox + lw},{oy + th} Z'
        )
        tl_sh_parts.append(f'\n    <path d="{d}" fill="#000000" fill-opacity="{a:.3f}"/>')
    tl_sh = "".join(tl_sh_parts)

    if r > 0 and b > 0:
        ri = max(1, r - b)
        tl_outer = (
            f'M {ox + pl + r},{oy + pt} '
            f'L {ox + lw},{oy + pt} '
            f'L {ox + lw},{oy + th} '
            f'L {ox + pl},{oy + th} '
            f'L {ox + pl},{oy + pt + r} '
            f'A {r},{r} 0 0 1 {ox + pl + r},{oy + pt} Z'
        )
        tl_inner = (
            f'M {ox + pl + b + ri},{oy + pt + b} '
            f'L {ox + lw},{oy + pt + b} '
            f'L {ox + lw},{oy + th} '
            f'L {ox + pl + b},{oy + th} '
            f'L {ox + pl + b},{oy + pt + b + ri} '
            f'A {ri},{ri} 0 0 1 {ox + pl + b + ri},{oy + pt + b} Z'
        )
        tl_body = (
            f'{tl_sh}'
            f'\n    <path d="{tl_outer}" fill="{border_hex}"/>'
            f'\n    <path d="{tl_inner}" fill="{bg_hex}"/>'
        )
    else:
        tl_body = f'\n    <rect x="{ox + pl}" y="{oy + pt}" width="{tl_w_inner}" height="{title_total_h}" fill="{bg_hex}"/>'
    els.append(
        f'  <g id="{prefix}-topleft">\n'
        f'    <rect x="{ox}" y="{oy}" width="{lw}" height="{th}" fill="none"/>'
        f'{tl_body}\n'
        f'  </g>'
    )

    # 4. Top-Right Corner (pure FILLED paths only — zero `stroke`, 0.0px seam)
    tr_x = ox + lw + c_w
    tr_w_inner = rw - pr
    tr_sh_parts: list[str] = []
    for _, dr, dt, _, a in shadow_layers:
        rx, ry = r + dr, r + dt
        ex = tr_x + tr_w_inner + dr
        sy = oy + pt - dt
        d = (
            f'M {tr_x},{sy} '
            f'L {ex - rx},{sy} '
            f'A {rx},{ry} 0 0 1 {ex},{sy + ry} '
            f'L {ex},{oy + th} '
            f'L {tr_x},{oy + th} Z'
        )
        tr_sh_parts.append(f'\n    <path d="{d}" fill="#000000" fill-opacity="{a:.3f}"/>')
    tr_sh = "".join(tr_sh_parts)

    if r > 0 and b > 0:
        ri = max(1, r - b)
        tr_outer = (
            f'M {tr_x},{oy + pt} '
            f'L {tr_x + tr_w_inner - r},{oy + pt} '
            f'A {r},{r} 0 0 1 {tr_x + tr_w_inner},{oy + pt + r} '
            f'L {tr_x + tr_w_inner},{oy + th} '
            f'L {tr_x},{oy + th} Z'
        )
        tr_inner = (
            f'M {tr_x},{oy + pt + b} '
            f'L {tr_x + tr_w_inner - b - ri},{oy + pt + b} '
            f'A {ri},{ri} 0 0 1 {tr_x + tr_w_inner - b},{oy + pt + b + ri} '
            f'L {tr_x + tr_w_inner - b},{oy + th} '
            f'L {tr_x},{oy + th} Z'
        )
        tr_body = (
            f'{tr_sh}'
            f'\n    <path d="{tr_outer}" fill="{border_hex}"/>'
            f'\n    <path d="{tr_inner}" fill="{bg_hex}"/>'
        )
    else:
        tr_body = f'\n    <rect x="{tr_x}" y="{oy + pt}" width="{tr_w_inner}" height="{title_total_h}" fill="{bg_hex}"/>'
    els.append(
        f'  <g id="{prefix}-topright">\n'
        f'    <rect x="{tr_x}" y="{oy}" width="{rw}" height="{th}" fill="none"/>'
        f'{tr_body}\n'
        f'  </g>'
    )

    # 5. Left Edge
    left_sh = "".join(
        f'\n    <rect x="{ox + pl - dl}" y="{oy + th}" width="{dl}" height="{c_h}" fill="#000000" fill-opacity="{a:.3f}"/>'
        for dl, _, _, _, a in shadow_layers
        if dl > 0
    )
    left_border = f'\n    <rect x="{ox + pl}" y="{oy + th}" width="{b}" height="{c_h}" fill="{border_hex}"/>' if b > 0 else ""
    left_inner = (
        f'\n    <rect x="{ox + pl + b}" y="{oy + th}" width="{lw - pl - b}" height="{c_h}" fill="{bg_hex}"/>'
        if lw - pl - b > 0
        else ""
    )
    els.append(
        f'  <g id="{prefix}-left">\n'
        f'    <rect x="{ox}" y="{oy + th}" width="{lw}" height="{c_h}" fill="none"/>'
        f'{left_sh}'
        f'{left_inner}{left_border}\n'
        f'  </g>'
    )

    # 6. Right Edge
    rx_edge = ox + lw + c_w
    right_sh = "".join(
        f'\n    <rect x="{rx_edge + tr_w_inner}" y="{oy + th}" width="{dr}" height="{c_h}" fill="#000000" fill-opacity="{a:.3f}"/>'
        for _, dr, _, _, a in shadow_layers
        if dr > 0
    )
    right_border = f'\n    <rect x="{rx_edge + tr_w_inner - b}" y="{oy + th}" width="{b}" height="{c_h}" fill="{border_hex}"/>' if b > 0 else ""
    right_inner = (
        f'\n    <rect x="{rx_edge}" y="{oy + th}" width="{tr_w_inner - b}" height="{c_h}" fill="{bg_hex}"/>'
        if tr_w_inner - b > 0
        else ""
    )
    els.append(
        f'  <g id="{prefix}-right">\n'
        f'    <rect x="{rx_edge}" y="{oy + th}" width="{rw}" height="{c_h}" fill="none"/>'
        f'{right_sh}'
        f'{right_inner}{right_border}\n'
        f'  </g>'
    )

    # 7. Bottom Edge
    by = oy + th + c_h
    b_inner_h = bh - pb
    bot_sh = "".join(
        f'\n    <rect x="{ox + lw}" y="{by + b_inner_h}" width="{c_w}" height="{db}" fill="#000000" fill-opacity="{a:.3f}"/>'
        for _, _, _, db, a in shadow_layers
        if db > 0
    )
    bot_border = f'\n    <rect x="{ox + lw}" y="{by + b_inner_h - b}" width="{c_w}" height="{b}" fill="{border_hex}"/>' if b > 0 else ""
    bot_fill = f'\n    <rect x="{ox + lw}" y="{by}" width="{c_w}" height="{b_inner_h}" fill="{bg_hex}"/>' if b_inner_h > 0 else ""
    els.append(
        f'  <g id="{prefix}-bottom">\n'
        f'    <rect x="{ox + lw}" y="{by}" width="{c_w}" height="{bh}" fill="none"/>'
        f'{bot_sh}'
        f'{bot_fill}{bot_border}\n'
        f'  </g>'
    )

    # 8. Bottom-Left Corner (pure FILLED paths, subtle 3px matte corner curve)
    bl_sh_parts: list[str] = []
    for dl, _, _, db, a in shadow_layers:
        rx, ry = r_bot + dl, r_bot + db
        sx = ox + pl - dl
        ey = by + b_inner_h + db
        d = (
            f'M {sx},{by} '
            f'L {ox + lw},{by} '
            f'L {ox + lw},{ey} '
            f'L {sx + rx},{ey} '
            f'A {rx},{ry} 0 0 1 {sx},{ey - ry} Z'
        )
        bl_sh_parts.append(f'\n    <path d="{d}" fill="#000000" fill-opacity="{a:.3f}"/>')
    bl_sh = "".join(bl_sh_parts)

    if r_bot > 0 and b > 0:
        ri_b = max(1, r_bot - b)
        bl_outer = (
            f'M {ox + pl},{by} '
            f'L {ox + lw},{by} '
            f'L {ox + lw},{by + b_inner_h} '
            f'L {ox + pl + r_bot},{by + b_inner_h} '
            f'A {r_bot},{r_bot} 0 0 1 {ox + pl},{by + b_inner_h - r_bot} Z'
        )
        bl_inner = (
            f'M {ox + pl + b},{by} '
            f'L {ox + lw},{by} '
            f'L {ox + lw},{by + b_inner_h - b} '
            f'L {ox + pl + b + ri_b},{by + b_inner_h - b} '
            f'A {ri_b},{ri_b} 0 0 1 {ox + pl + b},{by + b_inner_h - b - ri_b} Z'
        )
        bl_body = (
            f'{bl_sh}'
            f'\n    <path d="{bl_outer}" fill="{border_hex}"/>'
            f'\n    <path d="{bl_inner}" fill="{bg_hex}"/>'
        )
    else:
        bl_body = f'\n    <rect x="{ox + pl}" y="{by}" width="{tl_w_inner}" height="{b_inner_h}" fill="{bg_hex}"/>'
    els.append(
        f'  <g id="{prefix}-bottomleft">\n'
        f'    <rect x="{ox}" y="{by}" width="{lw}" height="{bh}" fill="none"/>'
        f'{bl_body}\n'
        f'  </g>'
    )

    # 9. Bottom-Right Corner (pure FILLED paths, subtle 3px matte corner curve)
    br_sh_parts: list[str] = []
    for _, dr, _, db, a in shadow_layers:
        rx, ry = r_bot + dr, r_bot + db
        ex = tr_x + tr_w_inner + dr
        ey = by + b_inner_h + db
        d = (
            f'M {tr_x},{by} '
            f'L {ex},{by} '
            f'L {ex},{ey - ry} '
            f'A {rx},{ry} 0 0 1 {ex - rx},{ey} '
            f'L {tr_x},{ey} Z'
        )
        br_sh_parts.append(f'\n    <path d="{d}" fill="#000000" fill-opacity="{a:.3f}"/>')
    br_sh = "".join(br_sh_parts)

    if r_bot > 0 and b > 0:
        ri_b = max(1, r_bot - b)
        br_outer = (
            f'M {tr_x},{by} '
            f'L {tr_x + tr_w_inner},{by} '
            f'L {tr_x + tr_w_inner},{by + b_inner_h - r_bot} '
            f'A {r_bot},{r_bot} 0 0 1 {tr_x + tr_w_inner - r_bot},{by + b_inner_h} '
            f'L {tr_x},{by + b_inner_h} Z'
        )
        br_inner = (
            f'M {tr_x},{by} '
            f'L {tr_x + tr_w_inner - b},{by} '
            f'L {tr_x + tr_w_inner - b},{by + b_inner_h - b - ri_b} '
            f'A {ri_b},{ri_b} 0 0 1 {tr_x + tr_w_inner - b - ri_b},{by + b_inner_h - b} '
            f'L {tr_x},{by + b_inner_h - b} Z'
        )
        br_body = (
            f'{br_sh}'
            f'\n    <path d="{br_outer}" fill="{border_hex}"/>'
            f'\n    <path d="{br_inner}" fill="{bg_hex}"/>'
        )
    else:
        br_body = f'\n    <rect x="{tr_x}" y="{by}" width="{tr_w_inner}" height="{b_inner_h}" fill="{bg_hex}"/>'
    els.append(
        f'  <g id="{prefix}-bottomright">\n'
        f'    <rect x="{tr_x}" y="{by}" width="{rw}" height="{bh}" fill="none"/>'
        f'{br_body}\n'
        f'  </g>'
    )

    return els, total_w, total_h


def _build_decoration_svg(flavor: dict[str, Any], geo: dict[str, Any]) -> str:
    c = flavor["colors"]
    r_md = geo["radius"]["md"]
    bw = geo["border"]["hairline"]
    # Total titlebar = TitleHeight (24) + TitleEdgeTop (4) + TitleEdgeBottom (4) = 32px
    title_total_h = geo["chrome"]["titlebarHeight"]
    title_max_h = title_total_h - 2
    has_shadow = str(geo["chrome"].get("shadowSize", "None")).lower() not in ("none", "false", "0", "")
    pad_l, pad_r, pad_t, pad_b = (12, 12, 8, 16) if has_shadow else (0, 0, 0, 0)

    groups = [
        ("decoration", c["surface"]["header"], c["border"]["outer"], 1.0 if has_shadow else 0.0, False, title_total_h),
        ("decoration-inactive", c["surface"]["headerInactive"], c["border"]["subtle"], 0.55 if has_shadow else 0.0, False, title_total_h),
        ("decoration-maximized", c["surface"]["header"], c["border"]["outer"], 0.0, True, title_max_h),
        ("decoration-maximized-inactive", c["surface"]["headerInactive"], c["border"]["subtle"], 0.0, True, title_max_h),
    ]

    all_els: list[str] = []
    x_cursor = 16
    max_h = 0
    for prefix, bg, border, sh_scale, is_max, th_val in groups:
        els, w, h = _aurorae_frame_group(
            prefix=prefix,
            ox=x_cursor,
            oy=16,
            bg_hex=bg,
            border_hex=border,
            radius=r_md,
            title_total_h=th_val,
            pad_l=pad_l,
            pad_r=pad_r,
            pad_t=pad_t,
            pad_b=pad_b,
            bw=bw,
            shadow_scale=sh_scale,
            maximized=is_max,
        )
        all_els.extend(els)
        x_cursor += w + 24
        max_h = max(max_h, h + 32)

    body = "\n".join(all_els)
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{x_cursor}" height="{max_h}" viewBox="0 0 {x_cursor} {max_h}">\n'
        f'{body}\n'
        f'</svg>\n'
    )


# All 9 standard KWin Aurorae titlebar button glyphs (24x24 icon space scaled to 12x12 centered inside 24x22 box)
AURORAE_BUTTON_GLYPHS: dict[str, str] = {
    "close": '<path d="M7 7L17 17M17 7L7 17" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/>',
    "maximize": '<rect x="6.5" y="6.5" width="11" height="11" rx="1.5" stroke="{col}" stroke-width="1.7" fill="none"/>',
    "restore": '<rect x="5.5" y="8.5" width="9" height="9" rx="1.2" stroke="{col}" stroke-width="1.6" fill="none"/><path d="M8.5 8.5V6.5C8.5 5.95 8.95 5.5 9.5 5.5H17.5C18.05 5.5 18.5 5.95 18.5 6.5V14.5C18.5 15.05 18.05 15.5 17.5 15.5H14.5" stroke="{col}" stroke-width="1.6" fill="none"/>',
    "minimize": '<path d="M6 12H18" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/>',
    "keepabove": '<path d="M7 15L12 10L17 15" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M7 8H17" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/>',
    "keepbelow": '<path d="M7 9L12 14L17 9" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M7 16H17" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/>',
    "alldesktops": '<circle cx="12" cy="12" r="4.2" stroke="{col}" stroke-width="1.7" fill="none"/><circle cx="12" cy="12" r="1.5" fill="{col}"/>',
    "help": '<path d="M9.5 9.2C9.5 7.8 10.6 6.8 12 6.8C13.4 6.8 14.5 7.8 14.5 9.1C14.5 10.4 13.3 10.9 12.5 11.6C12.1 12 12 12.5 12 13.2" stroke="{col}" stroke-width="1.7" stroke-linecap="round" fill="none"/><circle cx="12" cy="16.8" r="1.1" fill="{col}"/>',
    "applicationmenu": '<path d="M6 8H18M6 12H18M6 16H18" stroke="{col}" stroke-width="1.7" stroke-linecap="round"/>',
}


def _build_button_svg(button_name: str, flavor: dict[str, Any], geo: dict[str, Any]) -> str:
    """Emit a symmetric 24x22 Aurorae button SVG with all 7 standard KWin states."""
    c = flavor["colors"]
    r_sm = geo["radius"]["sm"]
    is_close = button_name == "close"
    glyph_tpl = AURORAE_BUTTON_GLYPHS[button_name]

    w, h = 24, 22
    # Each state: (id, bg_fill, border_stroke, icon_color, opacity)
    states = [
        ("active", None, None, c["text"]["secondary"], 1.0),
        (
            "hover",
            c["semantic"]["negativeBg"] if is_close else c["surface"]["hover"],
            c["semantic"]["negative"] if is_close else c["border"]["outer"],
            c["semantic"]["negative"] if is_close else c["text"]["primary"],
            1.0,
        ),
        (
            "pressed",
            c["semantic"]["negative"] if is_close else c["accent"]["surface"],
            c["semantic"]["negative"] if is_close else c["accent"]["border"],
            "#FFFFFF" if is_close else c["accent"]["primary"],
            1.0,
        ),
        ("inactive", None, None, c["text"]["disabled"], 0.85),
        (
            "hover-inactive",
            c["semantic"]["negativeBg"] if is_close else c["surface"]["elevated"],
            c["semantic"]["negative"] if is_close else c["border"]["subtle"],
            c["semantic"]["negative"] if is_close else c["text"]["secondary"],
            1.0,
        ),
        (
            "pressed-inactive",
            c["semantic"]["negative"] if is_close else c["accent"]["surface"],
            c["semantic"]["negative"] if is_close else c["accent"]["border"],
            "#FFFFFF" if is_close else c["accent"]["primary"],
            1.0,
        ),
        (
            "deactivated",
            None,
            None,
            c["text"]["disabled"],
            0.40,
        ),
        (
            "deactivated-inactive",
            None,
            None,
            c["text"]["disabled"],
            0.35,
        ),
    ]

    groups: list[str] = []
    for idx, (sid, bg, border, col, op) in enumerate(states):
        x = idx * 28
        bg_rect = ""
        if bg:
            stroke_attr = f' stroke="{border}" stroke-width="1"' if border else ""
            bg_rect = f'\n    <rect x="{x + 0.5}" y="0.5" width="{w - 1}" height="{h - 1}" rx="{r_sm}" fill="{bg}"{stroke_attr}/>'
        # Scale 24x24 icon space cleanly to 14x14 centered inside 24x22 box
        tx = x + (w - 14) / 2.0
        ty = (h - 14) / 2.0
        scale = 14.0 / 24.0
        glyph = glyph_tpl.format(col=col)
        # Plasma 6 Aurorae uses KSvg.FrameSvgItem(prefix: sid) -> requires id="{sid}-center"
        groups.append(
            f'  <g id="{sid}-center" opacity="{op:.2f}">\n'
            f'    <rect x="{x}" y="0" width="{w}" height="{h}" fill="none"/>'
            f'{bg_rect}\n'
            f'    <g transform="translate({tx:.1f},{ty:.1f}) scale({scale:.4f})">{glyph}</g>\n'
            f'  </g>'
        )

    total_w = len(states) * 28
    body = "\n".join(groups)
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{h}" viewBox="0 0 {total_w} {h}">\n'
        f'{body}\n'
        f'</svg>\n'
    )


def emit_aurorae_themes(tokens: dict[str, Any], dist_dir: Path) -> list[Path]:
    """Emit symmetric Aurorae Window Decoration themes for every flavor in tokens.json."""
    meta = tokens["meta"]
    geo = tokens["geometry"]
    chrome = geo["chrome"]
    written: list[Path] = []

    for flavor_key, flavor in tokens["flavors"].items():
        theme_id = flavor["kebabId"]  # alistair-graphite, alistair-moss
        aur_dir = dist_dir / "aurorae" / "themes" / theme_id
        c = flavor["colors"]

        metadata = {
            "KPackageStructure": "KWin/Aurorae",
            "KPlugin": {
                "Authors": [{"Name": meta["author"]}],
                "Description": f"{flavor['name']} symmetric Aurorae decoration — 6px corners, crisp 1px outer hairline, and 4px rounded-square button hovers (Left & Right layouts supported).",
                "Id": theme_id,
                "License": meta["license"],
                "Name": flavor["name"],
                "Version": meta["version"],
            },
        }
        written.append(_write(aur_dir / "metadata.json", json.dumps(metadata, indent=2) + "\n"))

        # Plasma 6 KDecoration3 Aurorae v2 KCM scanner reads metadata.desktop to list themes in System Settings
        metadata_desktop = "\n".join(
            [
                "[Desktop Entry]",
                f"Name={flavor['name']}",
                f"Comment={flavor['tagline']} — symmetric 6px matte Aurorae decoration",
                "Encoding=UTF-8",
                "Type=Service",
                f"X-KDE-PluginInfo-Author={meta['author']}",
                f"X-KDE-PluginInfo-Name={theme_id}",
                f"X-KDE-PluginInfo-Version={meta['version']}",
                f"X-KDE-PluginInfo-License={meta['license']}",
                "X-KDE-PluginInfo-EnabledByDefault=true",
                "",
            ]
        )
        written.append(_write(aur_dir / "metadata.desktop", metadata_desktop))

        has_shadow = str(chrome.get("shadowSize", "None")).lower() not in ("none", "false", "0", "")
        pad_l, pad_r, pad_t, pad_b = (12, 12, 8, 16) if has_shadow else (0, 0, 0, 0)
        rc = "\n".join(
            [
                "[General]",
                f"ActiveTextColor={_hex_to_rgb_csv(c['text']['primary'])}",
                f"InactiveTextColor={_hex_to_rgb_csv(c['text']['disabled'])}",
                "UseTextShadow=false",
                "TitleAlignment=Center",
                "TitleVerticalAlignment=Center",
                "Animation=120",
                f"Shadow={'true' if has_shadow else 'false'}",
                "",
                "[Layout]",
                f"BorderLeft={chrome['windowBorderSize']}",
                f"BorderRight={chrome['windowBorderSize']}",
                f"BorderBottom={max(2, chrome['windowBorderSize'] + 1)}",
                f"TitleHeight={chrome['titlebarHeight'] - 8}",
                "TitleEdgeTop=4",
                "TitleEdgeBottom=4",
                "TitleEdgeLeft=8",
                "TitleEdgeRight=8",
                "TitleBorderLeft=0",
                "TitleBorderRight=0",
                "ButtonWidth=24",
                f"ButtonHeight={chrome['buttonSize']}",
                f"ButtonSpacing={chrome['buttonSpacing']}",
                "ButtonMarginTop=1",
                "ButtonMarginTopMaximized=1",
                "ExplicitButtonSpacer=4",
                f"PaddingLeft={pad_l}",
                f"PaddingRight={pad_r}",
                f"PaddingTop={pad_t}",
                f"PaddingBottom={pad_b}",
                "BorderLeftMaximized=0",
                "BorderRightMaximized=0",
                "BorderBottomMaximized=0",
                "TitleEdgeTopMaximized=3",
                "TitleEdgeBottomMaximized=3",
                "TitleEdgeLeftMaximized=8",
                "TitleEdgeRightMaximized=8",
                "",
            ]
        )
        written.append(_write(aur_dir / f"{theme_id}rc", rc))
        written.append(_write(aur_dir / "decoration.svg", _build_decoration_svg(flavor, geo)))

        for btn_name in AURORAE_BUTTON_GLYPHS:
            written.append(_write(aur_dir / f"{btn_name}.svg", _build_button_svg(btn_name, flavor, geo)))

    return written
