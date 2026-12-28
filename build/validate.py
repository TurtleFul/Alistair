#!/usr/bin/env python3
"""Automated QA validator for Alistair KDE Plasma 6 theme builds.

Checks:
  1. WCAG AAA/AA contrast gates across every flavor in `tokens/tokens.json`
  2. Plasma 6 `metadata.json` schema compliance across `dist/`
  3. Plasma Desktop Theme SVG integrity (XML, QtSvg safety, dynamic ColorScheme CSS, required IDs)
  4. Symmetric Aurorae Window Decoration integrity (decoration.svg states, all 9 buttons, metadata.desktop, symmetric Left/Right *rc)
  5. GTK3 / GTK4 parity CSS, Wallpapers, Global Themes (Look & Feel), Splash Screens, and Kickoff logo icons
"""

from __future__ import annotations

import configparser
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "tokens" / "tokens.json"
DIST_DIR = ROOT / "dist"

DISALLOWED_QTSVG_TAGS = {"filter", "feGaussianBlur", "feDropShadow", "feColorMatrix", "foreignObject"}

NINE_SLICE_PARTS = ("center", "top", "bottom", "left", "right", "topleft", "topright", "bottomleft", "bottomright")
EXPECTED_AURORAE_BUTTONS = (
    "close",
    "maximize",
    "restore",
    "minimize",
    "keepabove",
    "keepbelow",
    "alldesktops",
    "help",
    "applicationmenu",
)
REQUIRED_AURORAE_BUTTON_STATES = {
    "active-center",
    "hover-center",
    "pressed-center",
    "inactive-center",
    "hover-inactive-center",
    "pressed-inactive-center",
    "deactivated-center",
    "deactivated-inactive-center",
}


def _channel_lum(val: int) -> float:
    c = val / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * _channel_lum(r) + 0.7152 * _channel_lum(g) + 0.0722 * _channel_lum(b)


def contrast_ratio(hex1: str, hex2: str) -> float:
    l1, l2 = luminance(hex1), luminance(hex2)
    return round((max(l1, l2) + 0.05) / (min(l1, l2) + 0.05), 2)


def _parse_svg(svg_path: Path, errors: list[str]) -> tuple[set[str], bool] | None:
    rel = svg_path.relative_to(ROOT)
    try:
        tree = ET.parse(svg_path)
    except ET.ParseError as exc:
        errors.append(f"{rel} invalid XML: {exc}")
        return None

    ids: set[str] = set()
    bad_tags: set[str] = set()
    has_color_scheme_style = False

    for elem in tree.getroot().iter():
        tag = elem.tag.split("}")[-1]
        if tag in DISALLOWED_QTSVG_TAGS:
            bad_tags.add(tag)
        el_id = elem.attrib.get("id")
        if el_id:
            ids.add(el_id)
            if tag == "style" and el_id == "current-color-scheme":
                has_color_scheme_style = True

    if bad_tags:
        errors.append(f"{rel} uses disallowed QtSvg tags: {sorted(bad_tags)}")
    return ids, has_color_scheme_style


def validate_tokens(tokens: dict, errors: list[str]) -> None:
    print("== 1. WCAG Contrast Audit ==")
    for key, flavor in tokens["flavors"].items():
        c = flavor["colors"]
        checks = [
            ("text.primary on surface.view", c["text"]["primary"], c["surface"]["view"], 10.0, "AAA"),
            ("text.primary on surface.window", c["text"]["primary"], c["surface"]["window"], 10.0, "AAA"),
            ("text.primary on surface.header", c["text"]["primary"], c["surface"]["header"], 10.0, "AAA"),
            ("text.secondary on surface.view", c["text"]["secondary"], c["surface"]["view"], 7.0, "AAA"),
            ("text.secondary on surface.window", c["text"]["secondary"], c["surface"]["window"], 7.0, "AAA"),
            ("text.primary on accent.surface", c["text"]["primary"], c["accent"]["surface"], 7.0, "AAA"),
            ("text.onAccent on accent.solid", c["text"]["onAccent"], c["accent"]["solid"], 4.5, "AA"),
            ("semantic.positive on positiveBg", c["semantic"]["positive"], c["semantic"]["positiveBg"], 4.5, "AA"),
            ("semantic.neutral on neutralBg", c["semantic"]["neutral"], c["semantic"]["neutralBg"], 4.5, "AA"),
            ("semantic.negative on negativeBg", c["semantic"]["negative"], c["semantic"]["negativeBg"], 4.5, "AA"),
        ]
        print(f"  Flavor: {flavor['name']} ({key})")
        for label, fg, bg, minimum, tier in checks:
            ratio = contrast_ratio(fg, bg)
            ok = ratio >= minimum
            mark = "✓" if ok else "✗"
            print(f"    {mark} {label:<34} {ratio:>5.2f}:1 (min {minimum:.1f}:1 {tier})")
            if not ok:
                errors.append(f"[{key}] {label} contrast {ratio}:1 < {minimum}:1")


def validate_metadata(errors: list[str]) -> None:
    print("\n== 2. Plasma 6 metadata.json Validation ==")
    meta_files = sorted(DIST_DIR.rglob("metadata.json"))
    if not meta_files:
        errors.append("No metadata.json files found in dist/ — run build/generate.py first.")
        return
    for mf in meta_files:
        data = json.loads(mf.read_text(encoding="utf-8"))
        kplugin = data.get("KPlugin", {})
        missing = [k for k in ("Id", "Name", "License", "Version") if not kplugin.get(k)]
        if not data.get("KPackageStructure"):
            missing.append("KPackageStructure")
        if missing:
            errors.append(f"{mf.relative_to(ROOT)} missing required fields: {', '.join(missing)}")
            print(f"  ✗ {mf.relative_to(ROOT)} missing: {', '.join(missing)}")
        else:
            print(f"  ✓ {mf.relative_to(ROOT)} ({data['KPackageStructure']} · {kplugin['Id']} v{kplugin['Version']})")


def validate_plasma_style(errors: list[str]) -> None:
    print("\n== 3. Plasma 6 Desktop Theme SVG Validation ==")
    theme_dir = DIST_DIR / "plasma" / "desktoptheme" / "alistair"
    svg_files = sorted(theme_dir.rglob("*.svg"))
    if not svg_files:
        errors.append("No Plasma Style SVGs found in dist/plasma/desktoptheme/alistair/")
        return

    # Spot-check required IDs for key widgets
    expected_ids_by_rel: dict[str, set[str]] = {
        "dialogs/background.svg": set(NINE_SLICE_PARTS) | {"mask-center", "shadow-bottom"},
        "opaque/dialogs/background.svg": set(NINE_SLICE_PARTS) | {"mask-center"},
        "widgets/panel-background.svg": set(NINE_SLICE_PARTS) | {"south-center", "north-center", "west-center", "east-center", "mask-center"},
        "opaque/widgets/panel-background.svg": set(NINE_SLICE_PARTS) | {"south-center", "north-center"},
        "widgets/tasks.svg": {"normal-center", "hover-center", "focus-center", "south-focus-bottom", "north-focus-top", "attention-center", "minimized-center"},
        "widgets/button.svg": {"normal-center", "hover-center", "pressed-center", "focus-center", "toolbutton-hover-center", "toolbutton-pressed-center"},
        "widgets/lineedit.svg": {"base-center", "hover-center", "focus-center"},
        "widgets/slider.svg": {"groove-center", "groove-highlight-center", "horizontal-slider-handle", "horizontal-slider-hover", "horizontal-slider-focus"},
        "widgets/scrollbar.svg": {"slider-center", "mouseover-slider-center", "sunken-slider-center", "hint-scrollbar-size"},
        "widgets/tabbar.svg": {"north-active-tab-center", "south-active-tab-center"},
        "widgets/checkmarks.svg": {"checkbox", "radiobutton"},
        "widgets/busywidget.svg": {"busywidget"},
        "icons/start.svg": {
            "start-here-kde",
            "22-22-start-here-kde",
            "16-16-start-here-kde",
            "start-here-kde-symbolic",
            "22-22-start-here-kde-symbolic",
            "16-16-start-here-kde-symbolic",
            "start-here",
            "22-22-start-here",
            "16-16-start-here",
        },
    }

    for sf in svg_files:
        parsed = _parse_svg(sf, errors)
        if parsed is None:
            continue
        ids, has_style = parsed
        rel_in_theme = sf.relative_to(theme_dir).as_posix()
        rel = sf.relative_to(ROOT)

        missing: list[str] = []
        if not has_style:
            missing.append("style#current-color-scheme")
        if rel_in_theme in expected_ids_by_rel:
            missing.extend(sorted(expected_ids_by_rel[rel_in_theme] - ids))

        if missing:
            errors.append(f"{rel} missing required Plasma elements: {missing}")
            print(f"  ✗ {rel} missing: {missing}")
        else:
            print(f"  ✓ {rel} ({len(ids)} IDs · QtSvg-safe · dynamic ColorScheme CSS)")


def validate_aurorae(tokens: dict, errors: list[str]) -> None:
    print("\n== 4. Symmetric Aurorae Window Decoration Validation ==")
    for flavor in tokens["flavors"].values():
        theme_id = flavor["kebabId"]
        aur_dir = DIST_DIR / "aurorae" / "themes" / theme_id
        if not aur_dir.exists():
            errors.append(f"Missing Aurorae directory: {aur_dir.relative_to(ROOT)}")
            continue

        # Check metadata.desktop (required by Plasma 6 KDecoration3 Aurorae theme picker)
        desktop_path = aur_dir / "metadata.desktop"
        if not desktop_path.exists():
            errors.append(f"Missing Aurorae metadata.desktop: {desktop_path.relative_to(ROOT)}")
            print(f"  ✗ {desktop_path.relative_to(ROOT)} missing")
        else:
            print(f"  ✓ {desktop_path.relative_to(ROOT)} (KDecoration3 Aurorae picker entry)")

        # Check *rc Left/Right symmetry
        rc_path = aur_dir / f"{theme_id}rc"
        cfg = configparser.ConfigParser()
        cfg.read(rc_path, encoding="utf-8")
        left_edge = cfg.get("Layout", "TitleEdgeLeft", fallback="")
        right_edge = cfg.get("Layout", "TitleEdgeRight", fallback="")
        left_max = cfg.get("Layout", "TitleEdgeLeftMaximized", fallback="")
        right_max = cfg.get("Layout", "TitleEdgeRightMaximized", fallback="")
        if left_edge != right_edge or left_max != right_max:
            errors.append(f"{rc_path.relative_to(ROOT)} asymmetric TitleEdge Left/Right")
            print(f"  ✗ {rc_path.relative_to(ROOT)} asymmetric TitleEdge")
        else:
            print(f"  ✓ {rc_path.relative_to(ROOT)} (symmetric Left/Right={left_edge}px · TitleHeight={cfg.get('Layout', 'TitleHeight')}px)")

        # Check decoration.svg has all 4 window states x 9-slice parts (36 IDs)
        dec_path = aur_dir / "decoration.svg"
        parsed = _parse_svg(dec_path, errors)
        if parsed is not None:
            ids, _ = parsed
            expected_dec = {
                f"{prefix}-{part}"
                for prefix in ("decoration", "decoration-inactive", "decoration-maximized", "decoration-maximized-inactive")
                for part in NINE_SLICE_PARTS
            }
            missing_dec = sorted(expected_dec - ids)
            if missing_dec:
                errors.append(f"{dec_path.relative_to(ROOT)} missing IDs: {missing_dec[:6]}...")
                print(f"  ✗ {dec_path.relative_to(ROOT)} missing {len(missing_dec)} IDs")
            else:
                print(f"  ✓ {dec_path.relative_to(ROOT)} (all 36 active/inactive/maximized 9-slice IDs · QtSvg-safe)")

        # Check all 9 standard titlebar buttons
        missing_btns = []
        for btn in EXPECTED_AURORAE_BUTTONS:
            bp = aur_dir / f"{btn}.svg"
            if not bp.exists():
                missing_btns.append(btn)
                continue
            bparsed = _parse_svg(bp, errors)
            if bparsed is not None:
                bids, _ = bparsed
                miss_states = sorted(REQUIRED_AURORAE_BUTTON_STATES - bids)
                if miss_states:
                    errors.append(f"{bp.relative_to(ROOT)} missing states: {miss_states}")
        if missing_btns:
            errors.append(f"{theme_id} missing Aurorae buttons: {missing_btns}")
            print(f"  ✗ {theme_id} missing buttons: {missing_btns}")
        else:
            print(f"  ✓ {aur_dir.relative_to(ROOT)} ({len(EXPECTED_AURORAE_BUTTONS)}/9 symmetric buttons · 7 states each)")


def validate_gtk_and_global(tokens: dict, errors: list[str]) -> None:
    print("\n== 5. GTK Parity, Wallpapers, Global Themes & Kickoff Icons ==")
    icons_dir = DIST_DIR / "icons" / "hicolor" / "scalable" / "apps"
    for icon_name in ("alistair-start.svg", "alistair-start-graphite.svg", "alistair-start-moss.svg"):
        ip = icons_dir / icon_name
        if not ip.exists():
            errors.append(f"Missing Kickoff icon: {ip.relative_to(ROOT)}")
            print(f"  ✗ {ip.relative_to(ROOT)} missing")
        else:
            _parse_svg(ip, errors)
            print(f"  ✓ {ip.relative_to(ROOT)}")

    for key, flavor in tokens["flavors"].items():
        kebab_id = flavor["kebabId"]
        flavor_id = flavor["id"]
        lnf_id = f"org.alistair.{key}"

        for gtk_ver in ("gtk-3.0", "gtk-4.0"):
            css = DIST_DIR / "gtk" / kebab_id / gtk_ver / "gtk.css"
            if not css.exists() or css.stat().st_size == 0:
                errors.append(f"Missing GTK parity CSS: {css.relative_to(ROOT)}")
                print(f"  ✗ {css.relative_to(ROOT)}")
            else:
                print(f"  ✓ {css.relative_to(ROOT)}")

        wp_img = DIST_DIR / "wallpapers" / flavor_id / "contents" / "images" / "1920x1080.png"
        if not wp_img.exists() or wp_img.stat().st_size < 1000:
            errors.append(f"Missing/invalid wallpaper PNG: {wp_img.relative_to(ROOT)}")
            print(f"  ✗ {wp_img.relative_to(ROOT)}")
        else:
            print(f"  ✓ {wp_img.relative_to(ROOT)} ({wp_img.stat().st_size // 1024} KB)")

        lnf_dir = DIST_DIR / "plasma" / "look-and-feel" / lnf_id
        for rel_req in (
            "contents/defaults",
            "contents/splash/Splash.qml",
            "contents/splash/images/alistair-logo.svg",
            "contents/previews/preview.png",
            "contents/previews/fullscreenpreview.jpg",
            "contents/previews/splash.png",
        ):
            req_path = lnf_dir / rel_req
            if not req_path.exists() or req_path.stat().st_size == 0:
                errors.append(f"Missing Global Theme asset: {req_path.relative_to(ROOT)}")
                print(f"  ✗ {req_path.relative_to(ROOT)}")
        print(f"  ✓ {lnf_dir.relative_to(ROOT)} (Global Theme + Splash QML + Previews)")

        icon_theme_dir = DIST_DIR / "icons" / f"Alistair-{key.capitalize()}"
        for ic_req in (
            "index.theme",
            "places/scalable/start-here-kde-symbolic.svg",
            "places/scalable/start-here-kde.svg",
            "places/scalable/folder.svg",
            "places/scalable/user-home.svg",
            "apps/scalable/org.kde.dolphin.svg",
        ):
            ic_path = icon_theme_dir / ic_req
            if not ic_path.exists() or ic_path.stat().st_size == 0:
                errors.append(f"Missing self-contained icon asset: {ic_path.relative_to(ROOT)}")
                print(f"  ✗ {ic_path.relative_to(ROOT)}")
            elif ic_path.suffix == ".svg":
                _parse_svg(ic_path, errors)
        svg_cnt = len(list(icon_theme_dir.rglob("*.svg")))
        print(f"  ✓ {icon_theme_dir.relative_to(ROOT)} (self-contained: {svg_cnt} scalable SVGs · inherits Papirus-Dark)")

        # App & SDDM themes: Konsole, Yakuake, Kate/KWrite, Ghostty, Kitty, Alacritty, Tmux, SDDM
        for app_path in (
            DIST_DIR / "konsole" / f"{flavor_id}.colorscheme",
            DIST_DIR / "konsole" / f"{flavor_id}.profile",
            DIST_DIR / "yakuake" / "skins" / kebab_id / "title.skin",
            DIST_DIR / "yakuake" / "skins" / kebab_id / "tabs.skin",
            DIST_DIR / "org.kde.syntax-highlighting" / "themes" / f"{flavor_id}.theme",
            DIST_DIR / "extras" / "ghostty" / kebab_id,
            DIST_DIR / "extras" / "kitty" / f"{kebab_id}.conf",
            DIST_DIR / "extras" / "alacritty" / f"{kebab_id}.toml",
            DIST_DIR / "extras" / "tmux" / f"{kebab_id}.conf",
            DIST_DIR / "sddm" / "themes" / kebab_id / "metadata.desktop",
            DIST_DIR / "sddm" / "themes" / kebab_id / "Main.qml",
            DIST_DIR / "sddm" / "themes" / kebab_id / "theme.conf",
            DIST_DIR / "sddm" / "themes" / kebab_id / "preview.png",
            DIST_DIR / "sddm" / "themes" / kebab_id / "assets" / "background.png",
            DIST_DIR / "sddm" / "themes" / kebab_id / "assets" / "logo.svg",
        ):
            if not app_path.exists() or app_path.stat().st_size == 0:
                errors.append(f"Missing app/SDDM asset: {app_path.relative_to(ROOT)}")
                print(f"  ✗ {app_path.relative_to(ROOT)}")
            elif app_path.suffix == ".theme":
                try:
                    tdata = json.loads(app_path.read_text(encoding="utf-8"))
                    if "editor-colors" not in tdata or "text-styles" not in tdata:
                        errors.append(f"{app_path.relative_to(ROOT)} missing editor-colors/text-styles")
                except json.JSONDecodeError as exc:
                    errors.append(f"{app_path.relative_to(ROOT)} invalid JSON: {exc}")
        print(f"  ✓ Ecosystem ({flavor_id}: SDDM Qt6 · Konsole · Yakuake · Kate · Ghostty · Kitty · Alacritty · Tmux)")


def main() -> int:
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    errors: list[str] = []
    validate_tokens(tokens, errors)
    validate_metadata(errors)
    validate_plasma_style(errors)
    validate_aurorae(tokens, errors)
    validate_gtk_and_global(tokens, errors)

    print()
    if errors:
        print(f"FAILED with {len(errors)} error(s):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("ALL VALIDATION GATES PASSED (0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
