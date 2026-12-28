#!/usr/bin/env python3
"""App & Ecosystem Theme Emitters:
  - Konsole (& Yakuake) `.colorscheme` + `.profile`
  - Yakuake native drop-down terminal skins (`dist/yakuake/skins/alistair-{graphite,moss}/`)
  - Kate / KWrite / KDevelop (`org.kde.syntax-highlighting/themes/*.theme`)
  - Ghostty, Kitty, Alacritty, and Tmux (`dist/extras/`)

All palettes compile directly from `tokens/tokens.json` so KDE apps and developer tools
stay 100% cohesive across Alistair Graphite & Moss.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _hex_to_rgb_csv(hex_color: str) -> str:
    h = hex_color.lstrip("#")
    return f"{int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)}"


def _blend_hex(fg_hex: str, bg_hex: str, weight: float) -> str:
    """Blend fg toward bg (weight=1.0 -> fg, weight=0.0 -> bg)."""
    fh, bh = fg_hex.lstrip("#"), bg_hex.lstrip("#")
    fr, fg_, fb = int(fh[0:2], 16), int(fh[2:4], 16), int(fh[4:6], 16)
    br, bg_, bb = int(bh[0:2], 16), int(bh[2:4], 16), int(bh[4:6], 16)
    r = int(fr * weight + br * (1.0 - weight) + 0.5)
    g = int(fg_ * weight + bg_ * (1.0 - weight) + 0.5)
    b = int(fb * weight + bb * (1.0 - weight) + 0.5)
    return f"#{r:02X}{g:02X}{b:02X}"


def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _emit_konsole(flavor: dict[str, Any], dist_dir: Path) -> list[Path]:
    c = flavor["colors"]
    term = c["terminal"]
    s = c["surface"]
    a = c["accent"]
    bg = term["background"]
    fg = term["foreground"]

    order = [
        ("Color0", "black", "brightBlack"),
        ("Color1", "red", "brightRed"),
        ("Color2", "green", "brightGreen"),
        ("Color3", "yellow", "brightYellow"),
        ("Color4", "blue", "brightBlue"),
        ("Color5", "magenta", "brightMagenta"),
        ("Color6", "cyan", "brightCyan"),
        ("Color7", "white", "brightWhite"),
    ]

    lines = [
        "[Background]",
        f"Color={_hex_to_rgb_csv(bg)}",
        "",
        "[BackgroundFaint]",
        f"Color={_hex_to_rgb_csv(s['windowAlt'])}",
        "",
        "[BackgroundIntense]",
        f"Color={_hex_to_rgb_csv(s['header'])}",
        "",
        "[Foreground]",
        f"Color={_hex_to_rgb_csv(fg)}",
        "",
        "[ForegroundFaint]",
        f"Color={_hex_to_rgb_csv(c['text']['disabled'])}",
        "",
        "[ForegroundIntense]",
        f"Color={_hex_to_rgb_csv(term['brightWhite'])}",
        "",
    ]

    for section, normal_key, intense_key in order:
        faint_hex = _blend_hex(term[normal_key], bg, 0.65)
        lines.extend(
            [
                f"[{section}]",
                f"Color={_hex_to_rgb_csv(term[normal_key])}",
                "",
                f"[{section}Faint]",
                f"Color={_hex_to_rgb_csv(faint_hex)}",
                "",
                f"[{section}Intense]",
                f"Color={_hex_to_rgb_csv(term[intense_key])}",
                "",
            ]
        )

    lines.extend(
        [
            "[General]",
            "Blur=false",
            f"Description={flavor['name']}",
            "Opacity=1",
            "Wallpaper=",
            "",
        ]
    )

    scheme_path = _write(dist_dir / "konsole" / f"{flavor['id']}.colorscheme", "\n".join(lines))

    # Matching Konsole Profile (also used by Yakuake & wired in Global Theme contents/defaults)
    profile = "\n".join(
        [
            "[Appearance]",
            f"ColorScheme={flavor['id']}",
            "Font=JetBrains Mono,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1",
            "UseFontLineChararacters=true",
            "",
            "[Cursor Options]",
            f"CustomCursorColor={_hex_to_rgb_csv(a['primary'])}",
            f"CustomCursorTextColor={_hex_to_rgb_csv(bg)}",
            "UseCustomCursorColor=true",
            "",
            "[General]",
            f"Name={flavor['name']}",
            "Parent=FALLBACK/",
            "TerminalMargin=6",
            "",
        ]
    )
    profile_path = _write(dist_dir / "konsole" / f"{flavor['id']}.profile", profile)

    return [scheme_path, profile_path]


def _emit_ghostty(flavor: dict[str, Any], dist_dir: Path) -> Path:
    """Emit native Ghostty theme file (`~/.config/ghostty/themes/alistair-{graphite,moss}`)."""
    c = flavor["colors"]
    term = c["terminal"]
    a = c["accent"]
    b = c["border"]

    palette_keys = [
        "black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
        "brightBlack", "brightRed", "brightGreen", "brightYellow",
        "brightBlue", "brightMagenta", "brightCyan", "brightWhite",
    ]
    palette_lines = [f"palette = {idx}={term[key]}" for idx, key in enumerate(palette_keys)]

    content = "\n".join(
        [
            f"# {flavor['name']} — Ghostty Theme",
            f"# {flavor['tagline']}",
            f"# Usage: copy to ~/.config/ghostty/themes/{flavor['kebabId']}",
            f"#        and set `theme = {flavor['kebabId']}` in ~/.config/ghostty/config",
            "",
            f"background = {term['background']}",
            f"foreground = {term['foreground']}",
            f"cursor-color = {a['primary']}",
            f"cursor-text = {term['background']}",
            f"selection-background = {a['surface']}",
            f"selection-foreground = {c['text']['primary']}",
            f"split-divider-color = {b['subtle']}",
            "",
            *palette_lines,
            "",
        ]
    )
    return _write(dist_dir / "extras" / "ghostty" / flavor["kebabId"], content)


def _emit_kate_theme(flavor: dict[str, Any], meta: dict[str, Any], dist_dir: Path) -> Path:
    """Emit native KDE KSyntaxHighlighting `.theme` JSON (Kate, KWrite, KDevelop)."""
    c = flavor["colors"]
    s = c["surface"]
    t = c["text"]
    a = c["accent"]
    b = c["border"]
    sem = c["semantic"]
    term = c["terminal"]

    theme_obj = {
        "metadata": {
            "name": flavor["name"],
            "revision": 1,
            "license": meta["license"],
            "copyright": [f"{meta['author']} — generated from tokens/tokens.json"],
        },
        "editor-colors": {
            "BackgroundColor": s["panel"],
            "BracketMatching": a["surface"],
            "CodeFolding": s["elevated"],
            "CurrentLine": s["header"],
            "CurrentLineNumber": t["primary"],
            "IconBorder": s["headerInactive"],
            "IndentationLine": b["subtle"],
            "LineNumbers": t["disabled"],
            "MarkBookmark": a["primary"],
            "MarkBreakpointActive": sem["negative"],
            "MarkBreakpointDisabled": t["disabled"],
            "MarkBreakpointReached": sem["neutral"],
            "MarkError": sem["negative"],
            "MarkExecution": sem["positive"],
            "MarkWarning": sem["neutral"],
            "ModifiedLines": sem["neutral"],
            "ReplaceHighlight": sem["positiveBg"],
            "SavedLines": sem["positive"],
            "SearchHighlight": sem["neutralBg"],
            "Separator": b["subtle"],
            "SpellChecking": sem["negative"],
            "TabMarker": b["outer"],
            "TemplateBackground": s["window"],
            "TemplateFocusedPlaceholder": a["surface"],
            "TemplatePlaceholder": s["elevated"],
            "TemplateReadOnlyPlaceholder": sem["negativeBg"],
            "TextSelection": a["surface"],
            "WordWrapMarker": b["subtle"],
        },
        "text-styles": {
            "Normal": {"text-color": t["primary"], "selected-text-color": t["primary"]},
            "Keyword": {"text-color": a["primary"], "bold": True},
            "ControlFlow": {"text-color": a["primary"], "bold": True},
            "Function": {"text-color": term["blue"]},
            "Variable": {"text-color": t["primary"]},
            "Operator": {"text-color": t["secondary"]},
            "BuiltIn": {"text-color": term["cyan"]},
            "Extension": {"text-color": term["brightCyan"]},
            "Preprocessor": {"text-color": term["magenta"]},
            "Attribute": {"text-color": sem["neutral"]},
            "Char": {"text-color": sem["positive"]},
            "SpecialChar": {"text-color": term["brightYellow"]},
            "String": {"text-color": sem["positive"]},
            "VerbatimString": {"text-color": term["brightGreen"]},
            "SpecialString": {"text-color": term["cyan"]},
            "Import": {"text-color": sem["link"]},
            "DataType": {"text-color": sem["neutral"]},
            "DecVal": {"text-color": term["brightYellow"]},
            "BaseN": {"text-color": term["brightYellow"]},
            "Float": {"text-color": term["brightYellow"]},
            "Constant": {"text-color": term["brightMagenta"]},
            "Comment": {"text-color": t["disabled"], "italic": True},
            "Documentation": {"text-color": _blend_hex(t["secondary"], t["disabled"], 0.45), "italic": True},
            "Annotation": {"text-color": sem["neutral"], "italic": True},
            "CommentVar": {"text-color": term["cyan"], "italic": True},
            "RegionMarker": {"text-color": a["primary"], "background-color": a["surface"]},
            "Information": {"text-color": term["blue"]},
            "Warning": {"text-color": sem["neutral"]},
            "Alert": {"text-color": sem["negative"], "background-color": sem["negativeBg"], "bold": True},
            "Error": {"text-color": sem["negative"], "underline": True},
            "Others": {"text-color": t["secondary"]},
        },
    }
    return _write(
        dist_dir / "org.kde.syntax-highlighting" / "themes" / f"{flavor['id']}.theme",
        json.dumps(theme_obj, indent=2) + "\n",
    )


def _emit_kitty(flavor: dict[str, Any], dist_dir: Path) -> Path:
    """Emit native Kitty terminal theme (`~/.config/kitty/themes/alistair-{graphite,moss}.conf`)."""
    c = flavor["colors"]
    term = c["terminal"]
    s = c["surface"]
    t = c["text"]
    a = c["accent"]
    b = c["border"]

    palette_keys = [
        "black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
        "brightBlack", "brightRed", "brightGreen", "brightYellow",
        "brightBlue", "brightMagenta", "brightCyan", "brightWhite",
    ]
    colors = [f"color{idx:<2} {term[key]}" for idx, key in enumerate(palette_keys)]

    content = "\n".join(
        [
            f"# {flavor['name']} — Kitty Theme",
            f"# {flavor['tagline']}",
            f"# Usage: include ~/.config/kitty/themes/{flavor['kebabId']}.conf",
            "",
            f"foreground              {term['foreground']}",
            f"background              {term['background']}",
            f"selection_foreground    {t['primary']}",
            f"selection_background    {a['surface']}",
            f"cursor                  {a['primary']}",
            f"cursor_text_color       {term['background']}",
            f"url_color               {c['semantic']['link']}",
            "",
            f"active_border_color     {a['primary']}",
            f"inactive_border_color   {b['subtle']}",
            f"active_tab_foreground   {t['primary']}",
            f"active_tab_background   {a['solid']}",
            f"inactive_tab_foreground {t['secondary']}",
            f"inactive_tab_background {s['header']}",
            f"tab_bar_background      {s['panel']}",
            "",
            *colors,
            "",
        ]
    )
    return _write(dist_dir / "extras" / "kitty" / f"{flavor['kebabId']}.conf", content)


def _emit_alacritty(flavor: dict[str, Any], dist_dir: Path) -> Path:
    """Emit native Alacritty TOML theme (`~/.config/alacritty/themes/alistair-{graphite,moss}.toml`)."""
    c = flavor["colors"]
    term = c["terminal"]
    t = c["text"]
    a = c["accent"]

    content = "\n".join(
        [
            f"# {flavor['name']} — Alacritty Theme",
            f"# Usage: general.import = [\"~/.config/alacritty/themes/{flavor['kebabId']}.toml\"]",
            "",
            "[colors.primary]",
            f'background = "{term["background"]}"',
            f'foreground = "{term["foreground"]}"',
            "",
            "[colors.cursor]",
            f'text = "{term["background"]}"',
            f'cursor = "{a["primary"]}"',
            "",
            "[colors.selection]",
            f'text = "{t["primary"]}"',
            f'background = "{a["surface"]}"',
            "",
            "[colors.normal]",
            f'black   = "{term["black"]}"',
            f'red     = "{term["red"]}"',
            f'green   = "{term["green"]}"',
            f'yellow  = "{term["yellow"]}"',
            f'blue    = "{term["blue"]}"',
            f'magenta = "{term["magenta"]}"',
            f'cyan    = "{term["cyan"]}"',
            f'white   = "{term["white"]}"',
            "",
            "[colors.bright]",
            f'black   = "{term["brightBlack"]}"',
            f'red     = "{term["brightRed"]}"',
            f'green   = "{term["brightGreen"]}"',
            f'yellow  = "{term["brightYellow"]}"',
            f'blue    = "{term["brightBlue"]}"',
            f'magenta = "{term["brightMagenta"]}"',
            f'cyan    = "{term["brightCyan"]}"',
            f'white   = "{term["brightWhite"]}"',
            "",
        ]
    )
    return _write(dist_dir / "extras" / "alacritty" / f"{flavor['kebabId']}.toml", content)


def _emit_tmux(flavor: dict[str, Any], dist_dir: Path) -> Path:
    """Emit minimal matte Tmux status-bar theme matching Alistair's docked panel."""
    c = flavor["colors"]
    s = c["surface"]
    t = c["text"]
    a = c["accent"]
    b = c["border"]

    content = "\n".join(
        [
            f"# {flavor['name']} — Tmux Theme",
            f"# Usage: source-file ~/.config/tmux/themes/{flavor['kebabId']}.conf",
            "",
            f'set -g status-style "bg={s["panel"]},fg={t["secondary"]}"',
            f'set -g pane-border-style "fg={b["subtle"]}"',
            f'set -g pane-active-border-style "fg={a["primary"]}"',
            f'set -g message-style "bg={s["header"]},fg={t["primary"]}"',
            f'set -g mode-style "bg={a["surface"]},fg={t["primary"]}"',
            f'set -g status-left "#[bg={a["solid"]},fg={t["onAccent"]},bold] #S #[bg={s["panel"]},fg={a["solid"]}] "',
            f'set -g status-right "#[fg={t["disabled"]}]%H:%M #[fg={b["outer"]}]│ #[fg={t["secondary"]}]#h "',
            f'setw -g window-status-format " #[fg={t["secondary"]}]#I:#W "',
            f'setw -g window-status-current-format "#[bg={a["surface"]},fg={t["primary"]},bold] #I:#W "',
            "",
        ]
    )
    return _write(dist_dir / "extras" / "tmux" / f"{flavor['kebabId']}.conf", content)


def _emit_yakuake_skin(flavor: dict[str, Any], meta: dict[str, Any], dist_dir: Path) -> list[Path]:
    """Emit clean matte Yakuake drop-down terminal skin (`dist/yakuake/skins/alistair-{graphite,moss}/`)."""
    c = flavor["colors"]
    s = c["surface"]
    t = c["text"]
    a = c["accent"]
    b = c["border"]
    sem = c["semantic"]

    skin_dir = dist_dir / "yakuake" / "skins" / flavor["kebabId"]
    title_dir = skin_dir / "title"
    tabs_dir = skin_dir / "tabs"
    written: list[Path] = []

    def solid_svg(w: int, h: int, fill: str, extra: str = "") -> str:
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            f'  <rect width="{w}" height="{h}" fill="{fill}"/>{extra}\n'
            f'</svg>\n'
        )

    # Titlebar SVGs (28px tall matte footer bar with crisp 1px top hairline)
    h_title = 28
    top_line = f'\n  <rect width="28" height="1" fill="{b["subtle"]}"/>'
    written.append(_write(title_dir / "back_center.svg", solid_svg(28, h_title, s["header"], top_line)))
    written.append(_write(title_dir / "back_left.svg", solid_svg(8, h_title, s["header"], f'\n  <rect width="8" height="1" fill="{b["subtle"]}"/>')))
    written.append(_write(title_dir / "back_right.svg", solid_svg(8, h_title, s["header"], f'\n  <rect width="8" height="1" fill="{b["subtle"]}"/>')))

    def btn_svg(bg: str, glyph: str) -> str:
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">\n'
            f'  <rect x="1" y="1" width="20" height="20" rx="4" fill="{bg}"/>\n'
            f'  {glyph}\n'
            f'</svg>\n'
        )

    for prefix, glyph_n, glyph_h, hover_bg in (
        ("quit", f'<path d="M7 7L15 15M15 7L7 15" stroke="{t["secondary"]}" stroke-width="1.6" stroke-linecap="round"/>',
         f'<path d="M7 7L15 15M15 7L7 15" stroke="{sem["negative"]}" stroke-width="1.6" stroke-linecap="round"/>', sem["negativeBg"]),
        ("config", f'<path d="M6 8H16M6 11H16M6 14H16" stroke="{t["secondary"]}" stroke-width="1.6" stroke-linecap="round"/>',
         f'<path d="M6 8H16M6 11H16M6 14H16" stroke="{t["primary"]}" stroke-width="1.6" stroke-linecap="round"/>', s["hover"]),
        ("focus", f'<circle cx="11" cy="11" r="3.5" fill="none" stroke="{t["secondary"]}" stroke-width="1.6"/>',
         f'<circle cx="11" cy="11" r="3.5" fill="{a["primary"]}" stroke="{a["primary"]}" stroke-width="1.6"/>', s["hover"]),
    ):
        written.append(_write(title_dir / f"{prefix}_up.svg", btn_svg("none", glyph_n)))
        written.append(_write(title_dir / f"{prefix}_over.svg", btn_svg(hover_bg, glyph_h)))
        written.append(_write(title_dir / f"{prefix}_down.svg", btn_svg(a["surface"], glyph_h)))

    title_skin = "\n".join(
        [
            "[Description]",
            f"Skin={flavor['name']}",
            f"Author={meta['author']}",
            "",
            "[Border]",
            f"red={int(b['outer'][1:3], 16)}",
            f"green={int(b['outer'][3:5], 16)}",
            f"blue={int(b['outer'][5:7], 16)}",
            "width=1",
            "",
            "[Background]",
            "back_image=title/back_center.svg",
            "left_corner=title/back_left.svg",
            "right_corner=title/back_right.svg",
            "",
            "[Text]",
            "x=10",
            "y=6",
            f"red={int(t['secondary'][1:3], 16)}",
            f"green={int(t['secondary'][3:5], 16)}",
            f"blue={int(t['secondary'][5:7], 16)}",
            "bold=false",
            "",
            "[QuitButton]",
            "x=6",
            "y=3",
            "up_image=title/quit_up.svg",
            "over_image=title/quit_over.svg",
            "down_image=title/quit_down.svg",
            "",
            "[ConfigButton]",
            "x=32",
            "y=3",
            "up_image=title/config_up.svg",
            "over_image=title/config_over.svg",
            "down_image=title/config_down.svg",
            "",
            "[FocusButton]",
            "x=58",
            "y=3",
            "up_image=title/focus_up.svg",
            "over_image=title/focus_over.svg",
            "down_image=title/focus_down.svg",
            "",
        ]
    )
    written.append(_write(skin_dir / "title.skin", title_skin))

    # Tabs bar SVGs (26px tall)
    h_tab = 26
    written.append(_write(tabs_dir / "back_image.svg", solid_svg(26, h_tab, s["panel"])))
    written.append(_write(tabs_dir / "selected_back.svg", solid_svg(26, h_tab, s["window"], f'\n  <rect y="{h_tab - 2}" width="26" height="2" fill="{a["primary"]}"/>')))
    written.append(_write(tabs_dir / "unselected_back.svg", solid_svg(26, h_tab, s["panel"])))
    written.append(_write(tabs_dir / "separator.svg", solid_svg(1, h_tab, b["subtle"])))
    written.append(_write(tabs_dir / "plus_up.svg", btn_svg("none", f'<path d="M11 6V16M6 11H16" stroke="{t["secondary"]}" stroke-width="1.6" stroke-linecap="round"/>')))
    written.append(_write(tabs_dir / "plus_over.svg", btn_svg(s["hover"], f'<path d="M11 6V16M6 11H16" stroke="{t["primary"]}" stroke-width="1.6" stroke-linecap="round"/>')))
    written.append(_write(tabs_dir / "minus_up.svg", btn_svg("none", f'<path d="M7 7L15 15M15 7L7 15" stroke="{t["secondary"]}" stroke-width="1.6" stroke-linecap="round"/>')))
    written.append(_write(tabs_dir / "minus_over.svg", btn_svg(sem["negativeBg"], f'<path d="M7 7L15 15M15 7L7 15" stroke="{sem["negative"]}" stroke-width="1.6" stroke-linecap="round"/>')))

    tabs_skin = "\n".join(
        [
            "[Background]",
            "back_image=tabs/back_image.svg",
            "left_corner=tabs/back_image.svg",
            "right_corner=tabs/back_image.svg",
            "",
            "[Tabs]",
            f"red={int(t['primary'][1:3], 16)}",
            f"green={int(t['primary'][3:5], 16)}",
            f"blue={int(t['primary'][5:7], 16)}",
            "selected_background=tabs/selected_back.svg",
            "unselected_background=tabs/unselected_back.svg",
            "separator_image=tabs/separator.svg",
            "selected_text_bold=true",
            "",
            "[PlusButton]",
            "x=4",
            "y=2",
            "up_image=tabs/plus_up.svg",
            "over_image=tabs/plus_over.svg",
            "down_image=tabs/plus_over.svg",
            "",
            "[MinusButton]",
            "x=4",
            "y=2",
            "up_image=tabs/minus_up.svg",
            "over_image=tabs/minus_over.svg",
            "down_image=tabs/minus_over.svg",
            "",
        ]
    )
    written.append(_write(skin_dir / "tabs.skin", tabs_skin))
    return written


def emit_app_themes(tokens: dict[str, Any], dist_dir: Path) -> list[Path]:
    """Emit Konsole, Yakuake, Kate/KWrite, Ghostty, Kitty, Alacritty, and Tmux themes."""
    written: list[Path] = []
    meta = tokens["meta"]
    for flavor in tokens["flavors"].values():
        written.extend(_emit_konsole(flavor, dist_dir))
        written.extend(_emit_yakuake_skin(flavor, meta, dist_dir))
        written.append(_emit_kate_theme(flavor, meta, dist_dir))
        written.append(_emit_ghostty(flavor, dist_dir))
        written.append(_emit_kitty(flavor, dist_dir))
        written.append(_emit_alacritty(flavor, dist_dir))
        written.append(_emit_tmux(flavor, dist_dir))
    return written
