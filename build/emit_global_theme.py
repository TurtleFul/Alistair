#!/usr/bin/env python3
"""Phase 8 emitters: Wallpapers, Plasma 6 Global Themes (Look & Feel), Splash Screens, and Kickoff Brand Icons.

Zero external dependencies: uses pure Python stdlib (`zlib`, `struct`, `math`) to render
anti-aliased 1920x1080 matte wallpapers and 800x500 Global Theme desktop previews cleanly
on both macOS and Linux.
"""

from __future__ import annotations

import json
import math
import shutil
import struct
import subprocess
import zlib
from pathlib import Path
from typing import Any


def _hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _clamp(v: float) -> int:
    if v <= 0:
        return 0
    if v >= 255:
        return 255
    return int(v + 0.5)


def _encode_png_rgb(width: int, height: int, rgb: bytearray) -> bytes:
    """Encode a raw RGB bytearray (width * height * 3) into a valid PNG."""
    stride = width * 3
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # Filter type 0 (None)
        row_start = y * stride
        raw.extend(rgb[row_start : row_start + stride])

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag)
        crc = zlib.crc32(data, crc) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    compressed = zlib.compress(bytes(raw), level=6)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", compressed)
        + chunk(b"IEND", b"")
    )


class Canvas:
    """Lightweight RGB pixel canvas with alpha-blended shapes for wallpapers & previews."""

    def __init__(self, width: int, height: int, bg: tuple[int, int, int]) -> None:
        self.w = width
        self.h = height
        self.buf = bytearray(bytes(bg) * (width * height))

    def blend_px(self, x: int, y: int, col: tuple[int, int, int], alpha: float) -> None:
        if x < 0 or x >= self.w or y < 0 or y >= self.h or alpha <= 0.0:
            return
        idx = (y * self.w + x) * 3
        if alpha >= 1.0:
            self.buf[idx] = col[0]
            self.buf[idx + 1] = col[1]
            self.buf[idx + 2] = col[2]
            return
        inv = 1.0 - alpha
        self.buf[idx] = int(self.buf[idx] * inv + col[0] * alpha + 0.5)
        self.buf[idx + 1] = int(self.buf[idx + 1] * inv + col[1] * alpha + 0.5)
        self.buf[idx + 2] = int(self.buf[idx + 2] * inv + col[2] * alpha + 0.5)

    def fill_rect(
        self,
        x0: int,
        y0: int,
        w: int,
        h: int,
        col: tuple[int, int, int],
        alpha: float = 1.0,
        radius: int = 0,
    ) -> None:
        x1 = min(self.w, x0 + w)
        y1 = min(self.h, y0 + h)
        sx0 = max(0, x0)
        sy0 = max(0, y0)
        if sx0 >= x1 or sy0 >= y1:
            return

        if radius <= 0 and alpha >= 1.0:
            row_bytes = bytes(col) * (x1 - sx0)
            row_len = len(row_bytes)
            for y in range(sy0, y1):
                start = (y * self.w + sx0) * 3
                self.buf[start : start + row_len] = row_bytes
            return

        r = min(radius, w // 2, h // 2)
        for y in range(sy0, y1):
            dy_top = (y0 + r) - y if y < y0 + r else 0
            dy_bot = y - (y0 + h - 1 - r) if y > y0 + h - 1 - r else 0
            dy = dy_top or dy_bot
            if dy > 0:
                inset = r - int(math.sqrt(max(0, r * r - dy * dy)) + 0.5)
            else:
                inset = 0
            rx0 = max(sx0, x0 + inset)
            rx1 = min(x1, x0 + w - inset)
            if rx0 >= rx1:
                continue
            if alpha >= 1.0:
                row_bytes = bytes(col) * (rx1 - rx0)
                start = (y * self.w + rx0) * 3
                self.buf[start : start + len(row_bytes)] = row_bytes
            else:
                for x in range(rx0, rx1):
                    self.blend_px(x, y, col, alpha)

    def stroke_rect(
        self,
        x0: int,
        y0: int,
        w: int,
        h: int,
        col: tuple[int, int, int],
        alpha: float = 1.0,
    ) -> None:
        self.fill_rect(x0, y0, w, 1, col, alpha)
        self.fill_rect(x0, y0 + h - 1, w, 1, col, alpha)
        self.fill_rect(x0, y0, 1, h, col, alpha)
        self.fill_rect(x0 + w - 1, y0, 1, h, col, alpha)

    def draw_circle_ring(
        self,
        cx: float,
        cy: float,
        radius: float,
        thickness: float,
        col: tuple[int, int, int],
        alpha: float,
    ) -> None:
        """Draw a smooth anti-aliased thin circular arc/ring by walking only near the perimeter."""
        half_t = max(0.6, thickness * 0.5)
        r_min = max(0.0, radius - half_t - 1.5)
        r_max = radius + half_t + 1.5
        y_start = max(0, int(cy - r_max))
        y_end = min(self.h - 1, int(cy + r_max))
        r_min_sq = r_min * r_min
        r_max_sq = r_max * r_max

        for y in range(y_start, y_end + 1):
            dy = y - cy
            dy2 = dy * dy
            if dy2 > r_max_sq:
                continue
            dx_outer = math.sqrt(r_max_sq - dy2)
            dx_inner = math.sqrt(r_min_sq - dy2) if dy2 < r_min_sq else 0.0

            spans = []
            if dx_inner > 0.0:
                spans.append((int(cx - dx_outer), int(cx - dx_inner) + 1))
                spans.append((int(cx + dx_inner), int(cx + dx_outer) + 1))
            else:
                spans.append((int(cx - dx_outer), int(cx + dx_outer) + 1))

            for sx, ex in spans:
                sx = max(0, sx)
                ex = min(self.w - 1, ex)
                for x in range(sx, ex + 1):
                    dist = abs(math.hypot(x - cx, dy) - radius)
                    if dist < half_t + 1.0:
                        cov = max(0.0, min(1.0, (half_t + 0.8 - dist)))
                        self.blend_px(x, y, col, alpha * cov)

    def draw_line(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        col: tuple[int, int, int],
        thickness: float = 1.5,
        alpha: float = 1.0,
    ) -> None:
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0) * 1.5))
        r = max(0, int(thickness * 0.5))
        for i in range(steps + 1):
            t = i / steps
            px = int(x0 + (x1 - x0) * t + 0.5)
            py = int(y0 + (y1 - y0) * t + 0.5)
            for oy in range(-r, r + 1):
                for ox in range(-r, r + 1):
                    if ox * ox + oy * oy <= (r + 0.5) * (r + 0.5):
                        self.blend_px(px + ox, py + oy, col, alpha)

    def fill_polygon(
        self,
        pts: list[tuple[float, float]],
        col: tuple[int, int, int],
        alpha: float = 1.0,
    ) -> None:
        """Scanline-fill a closed polygon (2x vertical supersampling for crisp edges)."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            sy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sy < y2) or (y2 <= sy < y1):
                    xs.append(x1 + (sy - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                x0 = max(0, int(math.ceil(xs[j])))
                x1 = min(self.w - 1, int(math.floor(xs[j + 1])))
                for x in range(x0, x1 + 1):
                    self.blend_px(x, y, col, alpha)

    def to_png(self) -> bytes:
        return _encode_png_rgb(self.w, self.h, self.buf)


def _render_matte_backdrop(
    width: int,
    height: int,
    flavor: dict[str, Any],
    scale_down: int = 4,
) -> Canvas:
    """Render a smooth, banding-free dark matte geometric wallpaper."""
    c = flavor["colors"]
    base = _hex_rgb(c["surface"]["panel"])
    mid = _hex_rgb(c["surface"]["view"])
    elev = _hex_rgb(c["surface"]["window"])
    acc_surf = _hex_rgb(c["accent"]["surface"])
    acc_pri = _hex_rgb(c["accent"]["primary"])
    wheat = _hex_rgb(c["semantic"]["neutral"])

    # Compute smooth low-frequency matte field on a smaller grid, then bilinear-upscale
    gw = max(16, width // scale_down)
    gh = max(16, height // scale_down)
    grid = bytearray(gw * gh * 3)

    for gy in range(gh):
        v = gy / max(1, gh - 1)
        row_off = gy * gw * 3
        for gx in range(gw):
            u = gx / max(1, gw - 1)

            # Calm diagonal matte base gradient
            diag = 0.55 * u + 0.45 * (1.0 - v)

            # Soft architectural tonal ridge centered upper-right
            dx1 = (u - 0.72) * 1.35
            dy1 = (v - 0.34) * 1.15
            glow1 = math.exp(-(dx1 * dx1 + dy1 * dy1) * 3.2)

            # Subtle counter-balance shadow/lift lower-left
            dx2 = (u - 0.22) * 1.4
            dy2 = (v - 0.76) * 1.3
            glow2 = math.exp(-(dx2 * dx2 + dy2 * dy2) * 4.0)

            # Gently blend matte tones (never loud or neon)
            r = base[0] * (1.0 - diag * 0.55) + mid[0] * (diag * 0.55)
            g = base[1] * (1.0 - diag * 0.55) + mid[1] * (diag * 0.55)
            b = base[2] * (1.0 - diag * 0.55) + mid[2] * (diag * 0.55)

            # Mix subtle flavor ridge (accent.surface)
            w1 = glow1 * 0.62
            r = r * (1.0 - w1) + acc_surf[0] * w1
            g = g * (1.0 - w1) + acc_surf[1] * w1
            b = b * (1.0 - w1) + acc_surf[2] * w1

            # Soft elevated lift on lower-left
            w2 = glow2 * 0.28
            r = r * (1.0 - w2) + elev[0] * w2
            g = g * (1.0 - w2) + elev[1] * w2
            b = b * (1.0 - w2) + elev[2] * w2

            idx = row_off + gx * 3
            grid[idx] = _clamp(r)
            grid[idx + 1] = _clamp(g)
            grid[idx + 2] = _clamp(b)

    # Fast bilinear upscale with 2x2 Bayer micro-dither to eliminate 8-bit banding
    canvas = Canvas(width, height, base)
    buf = canvas.buf
    dither = ((-0.5, 0.25), (0.5, -0.25))

    # Precompute X interpolation indices/weights
    x_map = []
    for x in range(width):
        fx = (x / max(1, width - 1)) * (gw - 1)
        x0 = int(fx)
        x1 = min(gw - 1, x0 + 1)
        tx = fx - x0
        x_map.append((x0 * 3, x1 * 3, 1.0 - tx, tx))

    for y in range(height):
        fy = (y / max(1, height - 1)) * (gh - 1)
        y0 = int(fy)
        y1 = min(gh - 1, y0 + 1)
        ty = fy - y0
        ity = 1.0 - ty
        r0 = y0 * gw * 3
        r1 = y1 * gw * 3
        out_row = y * width * 3
        d_row = dither[y & 1]

        for x, (ix0, ix1, itx, tx) in enumerate(x_map):
            a00 = r0 + ix0
            a10 = r0 + ix1
            a01 = r1 + ix0
            a11 = r1 + ix1
            d = d_row[x & 1]
            out_i = out_row + x * 3
            for ch in range(3):
                top = grid[a00 + ch] * itx + grid[a10 + ch] * tx
                bot = grid[a01 + ch] * itx + grid[a11 + ch] * tx
                v = int(top * ity + bot * ty + d + 0.5)
                buf[out_i + ch] = 0 if v < 0 else (255 if v > 255 else v)

    # Subtle architectural geometric contour rings (crisp at full resolution)
    s = min(width, height)
    cx = width * 0.78
    cy = height * 0.42
    canvas.draw_circle_ring(cx, cy, s * 0.42, max(1.0, s * 0.0014), acc_pri, 0.14)
    canvas.draw_circle_ring(cx, cy, s * 0.56, max(1.0, s * 0.0012), acc_pri, 0.08)
    canvas.draw_circle_ring(cx, cy, s * 0.70, max(1.0, s * 0.0011), wheat, 0.08)
    canvas.draw_circle_ring(width * 0.18, height * 0.88, s * 0.48, max(1.0, s * 0.0012), acc_pri, 0.06)

    return canvas


def _render_desktop_preview(flavor: dict[str, Any]) -> bytes:
    """Render an 800x500 Global Theme preview card showing the real flavor palette & chrome."""
    c = flavor["colors"]
    s = c["surface"]
    t = c["text"]
    a = c["accent"]
    sem = c["semantic"]

    canvas = _render_matte_backdrop(800, 500, flavor, scale_down=2)

    panel_bg = _hex_rgb(s["panel"])
    header_bg = _hex_rgb(s["header"])
    header_inact = _hex_rgb(s["headerInactive"])
    window_bg = _hex_rgb(s["window"])
    view_bg = _hex_rgb(s["view"])
    elev_bg = _hex_rgb(s["elevated"])
    border_col = _hex_rgb(c["border"]["subtle"])
    border_str = _hex_rgb(c["border"]["outer"])
    text_pri = _hex_rgb(t["primary"])
    text_sec = _hex_rgb(t["secondary"])
    acc_pri = _hex_rgb(a["primary"])
    acc_solid = _hex_rgb(a["solid"])
    acc_surf = _hex_rgb(a["surface"])
    wheat = _hex_rgb(sem["neutral"])
    pos = _hex_rgb(sem["positive"])
    neg = _hex_rgb(sem["negative"])

    # --- Back window: Dolphin (inactive) ---
    dx, dy, dw, dh = 290, 56, 446, 300
    canvas.fill_rect(dx + 4, dy + 8, dw, dh, (0, 0, 0), 0.30, radius=6)
    canvas.fill_rect(dx, dy, dw, dh, window_bg, 1.0, radius=6)
    canvas.fill_rect(dx, dy, dw, 28, header_inact, 1.0, radius=6)
    canvas.fill_rect(dx, dy + 22, dw, 6, header_inact, 1.0)
    canvas.stroke_rect(dx, dy, dw, dh, border_col, 1.0)
    # Sidebar + View
    canvas.fill_rect(dx + 1, dy + 28, 114, dh - 29, window_bg, 1.0)
    canvas.fill_rect(dx + 115, dy + 28, dw - 116, dh - 29, view_bg, 1.0)
    canvas.fill_rect(dx + 115, dy + 28, 1, dh - 29, border_col, 1.0)
    # Sidebar active row
    canvas.fill_rect(dx + 9, dy + 42, 98, 22, acc_surf, 1.0, radius=4)
    canvas.fill_rect(dx + 18, dy + 50, 54, 5, text_pri, 0.85, radius=2)
    for idx_r in range(5):
        canvas.fill_rect(dx + 18, dy + 74 + idx_r * 22, 62 - (idx_r % 3) * 10, 4, text_sec, 0.55, radius=2)
    # Folder tiles (Papirus violet / green)
    for row in range(2):
        for col_i in range(4):
            fx = dx + 142 + col_i * 72
            fy = dy + 52 + row * 82
            canvas.fill_rect(fx, fy, 18, 6, acc_pri, 0.80, radius=2)
            canvas.fill_rect(fx, fy + 4, 44, 30, acc_pri, 0.92, radius=3)
            canvas.fill_rect(fx + 6, fy + 42, 32, 4, text_sec, 0.70, radius=2)
    # Inactive titlebar glyphs
    canvas.fill_rect(dx + dw - 58, dy + 14, 8, 1, text_sec, 0.55)
    canvas.stroke_rect(dx + dw - 39, dy + 10, 8, 8, text_sec, 0.55)
    canvas.draw_line(dx + dw - 20, dy + 10, dx + dw - 13, dy + 17, text_sec, 1.0, 0.55)
    canvas.draw_line(dx + dw - 13, dy + 10, dx + dw - 20, dy + 17, text_sec, 1.0, 0.55)

    # --- Front window: System Settings (active) ---
    wx, wy, ww, wh = 66, 114, 442, 294
    canvas.fill_rect(wx + 5, wy + 10, ww, wh, (0, 0, 0), 0.40, radius=6)
    canvas.fill_rect(wx, wy, ww, wh, window_bg, 1.0, radius=6)
    canvas.fill_rect(wx, wy, ww, 30, header_bg, 1.0, radius=6)
    canvas.fill_rect(wx, wy + 24, ww, 6, header_bg, 1.0)
    canvas.stroke_rect(wx, wy, ww, wh, border_str, 1.0)
    # Window title bar text bar & symmetric Aurorae buttons
    canvas.fill_rect(wx + ww // 2 - 48, wy + 13, 96, 5, text_pri, 0.85, radius=2)
    canvas.fill_rect(wx + ww - 60, wy + 15, 8, 1, text_pri, 0.85)
    canvas.stroke_rect(wx + ww - 41, dy * 0 + wy + 11, 8, 8, text_pri, 0.85)
    canvas.draw_line(wx + ww - 22, wy + 11, wx + ww - 15, wy + 18, neg, 1.2, 0.90)
    canvas.draw_line(wx + ww - 15, wy + 11, wx + ww - 22, wy + 18, neg, 1.2, 0.90)
    # Left sidebar & right content pane
    canvas.fill_rect(wx + 1, wy + 30, 132, wh - 31, window_bg, 1.0)
    canvas.fill_rect(wx + 133, wy + 30, 1, wh - 31, border_col, 1.0)
    canvas.fill_rect(wx + 134, wy + 30, ww - 135, wh - 31, view_bg, 1.0)
    # Active calmed selection pill in sidebar
    canvas.fill_rect(wx + 10, wy + 46, 114, 24, acc_solid, 1.0, radius=4)
    canvas.fill_rect(wx + 22, wy + 55, 66, 5, text_pri, 0.95, radius=2)
    for idx_r in range(5):
        canvas.fill_rect(wx + 22, wy + 82 + idx_r * 26, 72 - (idx_r % 2) * 14, 4, text_sec, 0.65, radius=2)
    # Controls inside content pane (cards, slider, semantic pills, buttons)
    cx0 = wx + 154
    canvas.fill_rect(cx0, wy + 48, 266, 62, elev_bg, 1.0, radius=4)
    canvas.stroke_rect(cx0, wy + 48, 266, 62, border_col, 1.0)
    canvas.fill_rect(cx0 + 14, wy + 62, 110, 6, text_pri, 0.90, radius=2)
    canvas.fill_rect(cx0 + 14, wy + 78, 178, 4, text_sec, 0.60, radius=2)
    # Borderless matte slider
    canvas.fill_rect(cx0, wy + 130, 266, 6, elev_bg, 1.0, radius=3)
    canvas.fill_rect(cx0, wy + 130, 176, 6, acc_pri, 1.0, radius=3)
    canvas.fill_rect(cx0 + 170, wy + 125, 16, 16, acc_pri, 1.0, radius=8)
    # Semantic chips (Positive / Neutral / Negative)
    canvas.fill_rect(cx0, wy + 158, 76, 22, _hex_rgb(sem["positiveBg"]), 1.0, radius=4)
    canvas.fill_rect(cx0 + 14, wy + 167, 48, 4, pos, 0.95, radius=2)
    canvas.fill_rect(cx0 + 88, wy + 158, 76, 22, _hex_rgb(sem["neutralBg"]), 1.0, radius=4)
    canvas.fill_rect(cx0 + 102, wy + 167, 48, 4, wheat, 0.95, radius=2)
    canvas.fill_rect(cx0 + 176, wy + 158, 76, 22, _hex_rgb(sem["negativeBg"]), 1.0, radius=4)
    canvas.fill_rect(cx0 + 190, wy + 167, 48, 4, neg, 0.95, radius=2)
    # Bottom primary + secondary buttons
    canvas.fill_rect(cx0 + 186, wy + wh - 46, 80, 26, acc_solid, 1.0, radius=4)
    canvas.fill_rect(cx0 + 206, wy + wh - 35, 40, 4, text_pri, 0.95, radius=2)
    canvas.fill_rect(cx0 + 96, wy + wh - 46, 80, 26, elev_bg, 1.0, radius=4)
    canvas.stroke_rect(cx0 + 96, wy + wh - 46, 80, 26, border_col, 1.0)
    canvas.fill_rect(cx0 + 116, wy + wh - 35, 40, 4, text_sec, 0.85, radius=2)

    # --- Docked Bottom Panel ---
    ph = 36
    py = 500 - ph
    canvas.fill_rect(0, py, 800, ph, panel_bg, 1.0)
    canvas.fill_rect(0, py, 800, 1, border_col, 1.0)
    # Kickoff mini emblem (Horns + Wheat ring)
    canvas.fill_rect(12, py + 7, 22, 22, acc_surf, 0.9, radius=4)
    canvas.draw_line(17, py + 12, 23, py + 17, acc_pri, 1.8, 1.0)
    canvas.draw_line(29, py + 12, 23, py + 17, acc_pri, 1.8, 1.0)
    canvas.stroke_rect(20, py + 20, 6, 5, wheat, 1.0)
    # Active taskbar button with bottom accent bar
    canvas.fill_rect(44, py + 4, 34, 28, acc_pri, 0.18, radius=4)
    canvas.fill_rect(48, py + 32, 26, 3, acc_pri, 1.0, radius=1)
    canvas.fill_rect(54, py + 11, 14, 14, acc_pri, 0.85, radius=3)
    # Second taskbar button
    canvas.fill_rect(86, py + 11, 14, 14, text_sec, 0.65, radius=3)
    # System tray & clock on right
    canvas.fill_rect(734, py + 12, 46, 5, text_pri, 0.85, radius=2)
    canvas.fill_rect(742, py + 21, 38, 4, text_sec, 0.65, radius=2)
    canvas.fill_rect(710, py + 15, 8, 8, text_sec, 0.65, radius=4)
    canvas.fill_rect(694, py + 15, 8, 8, pos, 0.80, radius=4)

    return canvas.to_png()


def _render_splash_preview(flavor: dict[str, Any]) -> bytes:
    """Render an 800x500 Splash Screen preview thumbnail matching Splash.qml."""
    c = flavor["colors"]
    panel_bg = _hex_rgb(c["surface"]["panel"])
    elev_bg = _hex_rgb(c["surface"]["elevated"])
    acc_surf = _hex_rgb(c["accent"]["surface"])
    acc_pri = _hex_rgb(c["accent"]["primary"])
    wheat = _hex_rgb(c["semantic"]["neutral"])
    text_sec = _hex_rgb(c["text"]["secondary"])

    canvas = Canvas(800, 500, panel_bg)

    # Subtle matte radial halo behind the emblem
    cx, cy = 400.0, 215.0
    for r_ring, a_ring in ((135, 0.16), (110, 0.18), (85, 0.22)):
        canvas.draw_circle_ring(cx, cy, r_ring, 26.0, acc_surf, a_ring)
    canvas.draw_circle_ring(cx, cy, 150.0, 1.2, acc_pri, 0.14)
    canvas.draw_circle_ring(cx, cy, 185.0, 1.0, wheat, 0.08)

    # Horns & Hex Ring geometric emblem — exact Bezier silhouette from src/logo/alistair-logo.svg
    ox, oy, sc = 328.0, 138.0, 3.0

    def pt(vx: float, vy: float) -> tuple[float, float]:
        return ox + vx * sc, oy + vy * sc

    def cubic(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float], steps: int = 24) -> list[tuple[float, float]]:
        out = []
        for i in range(1, steps + 1):
            t = i / steps
            u = 1.0 - t
            x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
            y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
            out.append(pt(x, y))
        return out

    # Path 1: M11 8 C8 15 10.5 22 17 24.5 L24 22 L31 24.5 C37.5 22 40 15 37 8 C35.5 14 32 17.5 24 17.5 C16 17.5 12.5 14 11 8 Z
    horns_poly = [pt(11, 8)]
    horns_poly.extend(cubic((11, 8), (8, 15), (10.5, 22), (17, 24.5)))
    horns_poly.append(pt(24, 22))
    horns_poly.append(pt(31, 24.5))
    horns_poly.extend(cubic((31, 24.5), (37.5, 22), (40, 15), (37, 8)))
    horns_poly.extend(cubic((37, 8), (35.5, 14), (32, 17.5), (24, 17.5)))
    horns_poly.extend(cubic((24, 17.5), (16, 17.5), (12.5, 14), (11, 8)))
    canvas.fill_polygon(horns_poly, acc_pri, 1.0)

    # Path 2: M16 25.5 L24 23 L32 25.5 L29 31.5 H19 L16 25.5 Z
    shield_poly = [pt(16, 25.5), pt(24, 23), pt(32, 25.5), pt(29, 31.5), pt(19, 31.5)]
    canvas.fill_polygon(shield_poly, acc_pri, 0.86)

    # Path 3: Angular wheat hex nose ring
    ring_pts = [pt(18.5, 31.5), pt(16.5, 36.5), pt(20, 40.5), pt(28, 40.5), pt(31.5, 36.5), pt(29.5, 31.5)]
    for i in range(len(ring_pts) - 1):
        canvas.draw_line(ring_pts[i][0], ring_pts[i][1], ring_pts[i + 1][0], ring_pts[i + 1][1], wheat, 8.5, 1.0)

    # Flavor title bar placeholder & matte animated progress track matching Splash.qml
    canvas.fill_rect(354, 308, 92, 6, text_sec, 0.72, radius=3)
    canvas.fill_rect(318, 336, 164, 5, elev_bg, 1.0, radius=2)
    canvas.fill_rect(352, 336, 58, 5, acc_pri, 1.0, radius=2)

    return canvas.to_png()


def _write_jpeg_from_png(png_path: Path, jpg_path: Path) -> None:
    """Convert PNG to JPEG using macOS sips or ImageMagick if available, else copy PNG bytes."""
    sips = shutil.which("sips")
    if sips:
        res = subprocess.run(
            [sips, "-s", "format", "jpeg", "-s", "formatOptions", "90", str(png_path), "--out", str(jpg_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if res.returncode == 0 and jpg_path.exists():
            return
    magick = shutil.which("magick") or shutil.which("convert")
    if magick:
        res = subprocess.run(
            [magick, str(png_path), "-quality", "90", str(jpg_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if res.returncode == 0 and jpg_path.exists():
            return
    shutil.copy2(png_path, jpg_path)


def _splash_qml(flavor: dict[str, Any]) -> str:
    c = flavor["colors"]
    bg = c["surface"]["panel"]
    fg = c["text"]["secondary"]
    accent = c["accent"]["primary"]
    name = flavor["name"]
    return f"""/*
    SPDX-License-Identifier: GPL-3.0-or-later
    Alistair Plasma 6 Splash Screen ({name})
*/

import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {{
    id: root
    color: "{bg}"

    property int stage

    onStageChanged: {{
        if (stage == 1) {{
            content.opacity = 1;
        }} else if (stage == 5) {{
            busyIndicator.opacity = 0;
        }}
    }}

    Item {{
        id: content
        anchors.fill: parent
        opacity: 0

        Behavior on opacity {{
            OpacityAnimator {{
                duration: 450
                easing.type: Easing.InOutQuad
            }}
        }}

        Image {{
            id: logo
            readonly property real size: Kirigami.Units.gridUnit * 7.5
            anchors.centerIn: parent
            anchors.verticalCenterOffset: -Kirigami.Units.gridUnit * 1.5
            asynchronous: true
            source: "images/alistair-logo.svg"
            sourceSize.width: size
            sourceSize.height: size
        }}

        Text {{
            id: title
            anchors.top: logo.bottom
            anchors.topMargin: Kirigami.Units.largeSpacing * 1.5
            anchors.horizontalCenter: parent.horizontalCenter
            text: "{name}"
            color: "{fg}"
            font.pixelSize: 15
            font.weight: Font.Medium
            font.letterSpacing: 0.6
            textFormat: Text.PlainText
        }}

        Rectangle {{
            id: busyIndicator
            width: 112
            height: 3
            radius: 1.5
            color: "{c['surface']['elevated']}"
            anchors.top: title.bottom
            anchors.topMargin: Kirigami.Units.largeSpacing * 2.5
            anchors.horizontalCenter: parent.horizontalCenter
            clip: true

            Behavior on opacity {{
                OpacityAnimator {{
                    duration: 300
                }}
            }}

            Rectangle {{
                id: runner
                width: 40
                height: parent.height
                radius: 1.5
                color: "{accent}"
                x: -width

                SequentialAnimation on x {{
                    loops: Animation.Infinite
                    running: Kirigami.Units.longDuration > 1
                    NumberAnimation {{
                        from: -runner.width
                        to: busyIndicator.width
                        duration: 1300
                        easing.type: Easing.InOutCubic
                    }}
                }}
            }}
        }}
    }}
}}
"""


def emit_global_themes(tokens: dict[str, Any], dist_dir: Path, root_dir: Path) -> list[Path]:
    """Emit wallpapers, Plasma 6 Global Themes (Look & Feel), and Splash Screens."""
    meta = tokens["meta"]
    version = meta["version"]
    author = meta["author"]
    license_id = meta["license"]
    written: list[Path] = []

    # Per-flavor Wallpaper + Global Theme (Look & Feel) + Splash Screen
    for key, flavor in tokens["flavors"].items():
        flavor_id = flavor["id"]  # AlistairGraphite / AlistairMoss
        kebab_id = flavor["kebabId"]  # alistair-graphite / alistair-moss
        icon_theme_id = f"Alistair-{key.capitalize()}"  # Alistair-Graphite / Alistair-Moss
        lnf_id = f"org.alistair.{key}"
        name = flavor["name"]
        desc = flavor["description"]

        # --- Wallpaper Package ---
        wp_dir = dist_dir / "wallpapers" / flavor_id
        wp_img = wp_dir / "contents" / "images" / "1920x1080.png"
        wp_img_dark = wp_dir / "contents" / "images_dark" / "1920x1080.png"
        wp_img.parent.mkdir(parents=True, exist_ok=True)
        wp_img_dark.parent.mkdir(parents=True, exist_ok=True)

        wp_png = _render_matte_backdrop(1920, 1080, flavor, scale_down=4).to_png()
        wp_img.write_bytes(wp_png)
        wp_img_dark.write_bytes(wp_png)
        written.extend([wp_img, wp_img_dark])

        wp_meta = {
            "KPackageStructure": "Plasma/Wallpaper",
            "KPlugin": {
                "Authors": [{"Name": author}],
                "Id": flavor_id,
                "License": license_id,
                "Name": name,
                "Description": f"Matte geometric wallpaper for {name}",
                "Version": version,
            },
        }
        wp_meta_path = wp_dir / "metadata.json"
        wp_meta_path.write_text(json.dumps(wp_meta, indent=2) + "\n", encoding="utf-8")
        written.append(wp_meta_path)

        # --- Global Theme (Look & Feel) Package ---
        lnf_dir = dist_dir / "plasma" / "look-and-feel" / lnf_id
        lnf_contents = lnf_dir / "contents"
        (lnf_contents / "previews").mkdir(parents=True, exist_ok=True)
        (lnf_contents / "splash" / "images").mkdir(parents=True, exist_ok=True)

        kde_store = meta.get("kdeStore", {})
        flavor_store = kde_store.get("flavors", {}).get(key, {})
        kns_deps: list[str] = []
        if kde_store.get("colorSchemes"):
            kns_deps.append(f"kns://colorschemes.knsrc/api.kde-look.org/{kde_store['colorSchemes']}")
        if kde_store.get("plasmaStyle"):
            kns_deps.append(f"kns://plasma-themes.knsrc/api.kde-look.org/{kde_store['plasmaStyle']}")
        if flavor_store.get("aurorae"):
            kns_deps.append(f"kns://window-decorations.knsrc/api.kde-look.org/{flavor_store['aurorae']}")
        if flavor_store.get("icons"):
            kns_deps.append(f"kns://icons.knsrc/api.kde-look.org/{flavor_store['icons']}")
        if flavor_store.get("wallpaper"):
            kns_deps.append(f"kns://wallpaper.knsrc/api.kde-look.org/{flavor_store['wallpaper']}")

        lnf_meta: dict[str, Any] = {
            "KPackageStructure": "Plasma/LookAndFeel",
            "KPlugin": {
                "Authors": [{"Name": author}],
                "Category": "Global Themes",
                "Description": desc,
                "Id": lnf_id,
                "License": license_id,
                "Name": name,
                "ServiceTypes": ["Plasma/LookAndFeel"],
                "Version": version,
                "Website": "https://github.com/andrifann/Alistair",
            },
            "X-Plasma-APIVersion": "2",
        }
        if kns_deps:
            lnf_meta["X-KPackage-Dependencies"] = kns_deps
        lnf_meta_path = lnf_dir / "metadata.json"
        lnf_meta_path.write_text(json.dumps(lnf_meta, indent=2) + "\n", encoding="utf-8")
        written.append(lnf_meta_path)

        defaults_text = f"""[kdeglobals][KDE]
widgetStyle=Breeze

[kdeglobals][General]
ColorScheme={flavor_id}

[kdeglobals][Icons]
Theme={icon_theme_id}

[plasmarc][Theme]
name=alistair

[Wallpaper]
Image={flavor_id}

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__{kebab_id}

[ksplashrc][KSplash]
Theme={lnf_id}

[kscreenlockerrc][Greeter][Wallpaper][org.kde.image][General]
Image={flavor_id}

[konsolerc][Desktop Entry]
DefaultProfile={flavor_id}.profile
"""
        defaults_path = lnf_contents / "defaults"
        defaults_path.write_text(defaults_text, encoding="utf-8")
        written.append(defaults_path)

        # Splash Screen QML + flavor logo
        splash_qml_path = lnf_contents / "splash" / "Splash.qml"
        splash_qml_path.write_text(_splash_qml(flavor), encoding="utf-8")
        written.append(splash_qml_path)

        logo_src = root_dir / "src" / "logo" / ("alistair-logo-moss.svg" if key == "moss" else "alistair-logo.svg")
        splash_logo_dst = lnf_contents / "splash" / "images" / "alistair-logo.svg"
        shutil.copy2(logo_src, splash_logo_dst)
        written.append(splash_logo_dst)

        # Desktop & Splash preview thumbnails (prefer real Plasma 6 desktop screenshots when present)
        preview_png = lnf_contents / "previews" / "preview.png"
        preview_jpg = lnf_contents / "previews" / "fullscreenpreview.jpg"
        splash_png = lnf_contents / "previews" / "splash.png"
        real_shot = root_dir / "docs" / "screenshots" / f"{key}.png"
        if real_shot.exists():
            shutil.copy2(real_shot, preview_png)
            _write_jpeg_from_png(real_shot, preview_jpg)
        else:
            preview_png.write_bytes(_render_desktop_preview(flavor))
            _write_jpeg_from_png(preview_png, preview_jpg)
        splash_png.write_bytes(_render_splash_preview(flavor))
        written.extend([preview_png, preview_jpg, splash_png])

    return written
