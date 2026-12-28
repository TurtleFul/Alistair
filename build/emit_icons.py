#!/usr/bin/env python3
"""Self-contained KDE Plasma 6 Icon Overlay Themes (`dist/icons/Alistair-{Graphite,Moss}/`).

Generates 100% standalone, pure-vector scalable icon overlay themes directly at build time
so installing Alistair from KDE Store / "Get New..." works out of the box with ZERO install
scripts or runtime mutations of system icon themes.

Each overlay inherits `Papirus-Dark,Papirus,breeze-dark,hicolor` for all 5,000+ app/action/
status icons while providing flavor-matched scalable SVGs for:
  - Kickoff launcher (`start-here-kde-symbolic`, `start-here-kde`, `start-here`, etc.)
  - Dolphin file manager app icon (`org.kde.dolphin`, `dolphin`)
  - All standard Dolphin / KDE folder icons (`folder`, `user-home`, `user-desktop`,
    `folder-documents`, `folder-downloads`, `folder-music`, `folder-pictures`,
    `folder-videos`, `folder-templates`, `folder-publicshare`, `folder-network`, etc.)
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

# Flavor folder & Dolphin palettes (Papirus-harmonized matte tones)
FLAVOR_ICON_PALETTES: dict[str, dict[str, str]] = {
    "graphite": {
        "body": "#7E57C2",   # matches Papirus violet folder body
        "tab": "#5D399B",    # deep matte amethyst back tab
        "glyph": "#2D1C4D",  # crisp dark violet cutout glyph
        "paper": "#DDDCE4",  # subtle cool matte paper sheet
    },
    "moss": {
        "body": "#518472",   # muted moss-eucalyptus pine
        "tab": "#396153",    # deep matte pine back tab
        "glyph": "#192E26",  # crisp deep moss cutout glyph
        "paper": "#D8E0DC",  # subtle soft matte paper sheet
    },
}

# Crisp 48x48 centered cutout glyphs (drawn inside front folder body y=16..42, center ~24,29)
FOLDER_GLYPHS: dict[str, str] = {
    "plain": "",
    "home": (
        '<path fill="{g}" d="M24 21.5L17 28h2.2v6.2c0 .44.36.8.8.8h2.8v-4.2h2.4V35H28'
        'c.44 0 .8-.36.8-.8V28H31L24 21.5z"/>'
    ),
    "desktop": (
        '<path fill="{g}" d="M17.5 22c-.83 0-1.5.67-1.5 1.5v8c0 .83.67 1.5 1.5 1.5h4.5v1.5h-2v1.5h8v-1.5h-2V33h4.5'
        'c.83 0 1.5-.67 1.5-1.5v-8c0-.83-.67-1.5-1.5-1.5h-13zm.5 2h12v7H18v-7z"/>'
    ),
    "documents": (
        '<path fill="{g}" d="M19 22c-.55 0-1 .45-1 1v12c0 .55.45 1 1 1h10c.55 0 1-.45 1-1v-9l-4-4h-7zm6 1.5L28.5 27H25v-3.5z"/>'
    ),
    "download": (
        '<path fill="{g}" d="M22.5 22v6.5H19.5L24 33.5l4.5-5h-3V22h-3zM18 34.5V36h12v-1.5H18z"/>'
    ),
    "music": (
        '<path fill="{g}" d="M22 22v7.8c-.45-.2-.96-.3-1.5-.3-1.66 0-3 1.12-3 2.5s1.34 2.5 3 2.5 3-1.12 3-2.5V25.5h5v3.3'
        'c-.45-.2-.96-.3-1.5-.3-1.66 0-3 1.12-3 2.5s1.34 2.5 3 2.5 3-1.12 3-2.5V22h-8z"/>'
    ),
    "pictures": (
        '<path fill="{g}" d="M18 22.5c-.55 0-1 .45-1 1v11c0 .55.45 1 1 1h12c.55 0 1-.45 1-1v-11c0-.55-.45-1-1-1H18z'
        'm1.5 10l3-4 2.2 2.7 1.8-2.2 3 3.5h-10z"/>'
    ),
    "videos": (
        '<path fill="{g}" d="M17.5 24c-.83 0-1.5.67-1.5 1.5v7c0 .83.67 1.5 1.5 1.5h9c.83 0 1.5-.67 1.5-1.5v-2.1l4 2.6v-8l-4 2.6v-2.1c0-.83-.67-1.5-1.5-1.5h-9z"/>'
    ),
    "templates": (
        '<path fill="{g}" d="M19 22c-.55 0-1 .45-1 1v12c0 .55.45 1 1 1h10c.55 0 1-.45 1-1V23c0-.55-.45-1-1-1h-10z'
        'm1.5 2h7v10h-7V24zm1.5 2v1.5h4V26h-4zm0 3v1.5h4V29h-4zm0 3v1.5h2.5V32H22z"/>'
    ),
    "public": (
        '<circle fill="{g}" cx="24" cy="25.2" r="2.8"/>'
        '<path fill="{g}" d="M18 34.5c0-2.6 2.7-4.5 6-4.5s6 1.9 6 4.5V35H18v-.5z"/>'
    ),
    "network": (
        '<circle fill="none" stroke="{g}" stroke-width="1.8" cx="24" cy="29" r="6"/>'
        '<ellipse fill="none" stroke="{g}" stroke-width="1.4" cx="24" cy="29" rx="2.8" ry="6"/>'
        '<path fill="none" stroke="{g}" stroke-width="1.4" d="M18.3 29h11.4M19.5 25.8h9M19.5 32.2h9"/>'
    ),
    "recent": (
        '<circle fill="none" stroke="{g}" stroke-width="1.9" cx="24" cy="29" r="6"/>'
        '<path fill="none" stroke="{g}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M24 25.5V29l2.6 1.6"/>'
    ),
    "favorites": (
        '<path fill="{g}" d="M24 22.5l1.95 4.1 4.55.55-3.35 3.1.85 4.45L24 32.5l-4 2.2.85-4.45-3.35-3.1 4.55-.55L24 22.5z"/>'
    ),
    "code": (
        '<path fill="none" stroke="{g}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
        'd="M20.5 25.5L17 29l3.5 3.5M27.5 25.5L31 29l-3.5 3.5M25.2 24.5l-2.4 9"/>'
    ),
    "git": (
        '<circle fill="{g}" cx="20.5" cy="24.5" r="2"/>'
        '<circle fill="{g}" cx="20.5" cy="33.5" r="2"/>'
        '<circle fill="{g}" cx="27.5" cy="27" r="2"/>'
        '<path fill="none" stroke="{g}" stroke-width="1.8" d="M20.5 26.5v5M20.5 31.5c0-2.5 7-1 7-2.5"/>'
    ),
    "games": (
        '<path fill="{g}" d="M18.5 25c-1.4 0-2.5 1.3-2.5 3.2 0 2.3.8 4.8 2.2 4.8.9 0 1.6-.9 2.3-1.8h7c.7.9 1.4 1.8 2.3 1.8'
        ' 1.4 0 2.2-2.5 2.2-4.8 0-1.9-1.1-3.2-2.5-3.2h-11zm1.5 1.8h1.4v1.4h1.4v1.4h-1.4V31H20v-1.4h-1.4v-1.4H20v-1.4z'
        'm7.8.6a1 1 0 1 1 0 2 1 1 0 0 1 0-2zm-1.8 1.6a1 1 0 1 1 0 2 1 1 0 0 1 0-2z"/>'
    ),
    "cloud": (
        '<path fill="{g}" d="M21 34h7.5a3.5 3.5 0 0 0 .5-6.96A4.8 4.8 0 0 0 19.8 26a3.7 3.7 0 0 0 1.2 8z"/>'
    ),
    "locked": (
        '<path fill="{g}" d="M24 22.5a3.5 3.5 0 0 0-3.5 3.5v2H19c-.55 0-1 .45-1 1v5.5c0 .55.45 1 1 1h10c.55 0 1-.45 1-1V29'
        'c0-.55-.45-1-1-1h-1.5v-2a3.5 3.5 0 0 0-3.5-3.5zm-1.8 3.5a1.8 1.8 0 1 1 3.6 0v2h-3.6v-2z"/>'
    ),
    "applications": (
        '<rect fill="{g}" x="18.5" y="23.5" width="4.5" height="4.5" rx="1"/>'
        '<rect fill="{g}" x="25" y="23.5" width="4.5" height="4.5" rx="1"/>'
        '<rect fill="{g}" x="18.5" y="30" width="4.5" height="4.5" rx="1"/>'
        '<rect fill="{g}" x="25" y="30" width="4.5" height="4.5" rx="1"/>'
    ),
    "archive": (
        '<path fill="{g}" d="M22.5 22v2h1.5v-2h-1.5zm1.5 2v2h1.5v-2H24zm-1.5 2v2h1.5v-2h-1.5zm1.5 2v2h1.5v-2H24z'
        'm-2 2.5v4c0 .55.45 1 1 1h2c.55 0 1-.45 1-1v-4h-4zm1.2 1.2h1.6v1.6h-1.6v-1.6z"/>'
    ),
}

# Map KDE/Dolphin icon filenames -> glyph key
FOLDER_ICON_MAP: dict[str, str] = {
    "folder.svg": "plain",
    "inode-directory.svg": "plain",
    "folder-open.svg": "plain",
    "user-home.svg": "home",
    "folder-home.svg": "home",
    "user-desktop.svg": "desktop",
    "folder-desktop.svg": "desktop",
    "folder-documents.svg": "documents",
    "folder-download.svg": "download",
    "folder-downloads.svg": "download",
    "folder-music.svg": "music",
    "folder-sound.svg": "music",
    "folder-pictures.svg": "pictures",
    "folder-images.svg": "pictures",
    "folder-photo.svg": "pictures",
    "folder-videos.svg": "videos",
    "folder-video.svg": "videos",
    "folder-templates.svg": "templates",
    "folder-publicshare.svg": "public",
    "folder-public.svg": "public",
    "folder-image-people.svg": "public",
    "folder-network.svg": "network",
    "folder-remote.svg": "network",
    "folder-recent.svg": "recent",
    "folder-favorites.svg": "favorites",
    "folder-bookmarks.svg": "favorites",
    "user-bookmarks.svg": "favorites",
    "folder-code.svg": "code",
    "folder-development.svg": "code",
    "folder-script.svg": "code",
    "folder-git.svg": "git",
    "folder-github.svg": "git",
    "folder-gitlab.svg": "git",
    "folder-games.svg": "games",
    "folder-cloud.svg": "cloud",
    "folder-locked.svg": "locked",
    "folder-applications.svg": "applications",
    "folder-activities.svg": "applications",
    "folder-tar.svg": "archive",
}

START_ICON_NAMES = (
    "start-here-kde-symbolic.svg",
    "start-here-kde.svg",
    "start-here-kde-plasma-symbolic.svg",
    "start-here-kde-plasma.svg",
    "start-here-symbolic.svg",
    "start-here.svg",
)


def _folder_svg(palette: dict[str, str], glyph_key: str) -> str:
    glyph = FOLDER_GLYPHS[glyph_key].format(g=palette["glyph"]) if glyph_key != "plain" else ""
    paper = (
        f'  <rect fill="{palette["paper"]}" width="36" height="16" x="6" y="13" rx="2" ry="2"/>\n'
        if glyph_key != "plain"
        else ""
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <rect fill="#000000" fill-opacity="0.20" width="40" height="26" x="4" y="17" rx="2" ry="2"/>
  <path fill="{palette['tab']}" d="M4 34c0 1.108.892 2 2 2h36c1.108 0 2-.892 2-2V12c0-1.108-.892-2-2-2H24c-3 0-4-4-7-4H6c-1.108 0-2 .892-2 2z"/>
  <rect fill="#000000" fill-opacity="0.18" width="40" height="26" x="4" y="15" rx="2" ry="2"/>
{paper}  <rect fill="{palette['body']}" width="40" height="26" x="4" y="16" rx="2" ry="2"/>
  <path fill="#FFFFFF" fill-opacity="0.10" d="M6 6c-1.108 0-2 .892-2 2v1c0-1.108.892-2 2-2h11c3 0 4 4 7 4h18c1.108 0 2 .892 2 2v-1c0-1.108-.892-2-2-2H24c-3 0-4-4-7-4z"/>
  {glyph}
</svg>
"""


def _dolphin_app_svg(palette: dict[str, str]) -> str:
    """Clean Papirus-harmonized Dolphin file manager app icon in exact flavor colors."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <path fill="#000000" fill-opacity="0.22" d="M20 20c-1 0-2 2-3.93 2H4v18c0 3 3 3 3 3h34c0 0 3 0 3-3V20z"/>
  <path fill="{palette['tab']}" d="M4 26h40V12c0-3-3-3-3-3H24c-1 0-2.12-3-3.94-3H7S4 6 4 9z"/>
  <rect fill="{palette['paper']}" width="38" height="9" x="5" y="13" rx="1.2" ry="1.2"/>
  <path fill="{palette['body']}" d="M20 19c-1 0-2 2-3.93 2H4v18c0 3 3 3 3 3h34c0 0 3 0 3-3V19z"/>
  <path fill="#FFFFFF" fill-opacity="0.12" d="M7 6S4 6 4 9v1c0-3 3-3 3-3h13.06C21.88 7 23 10 24 10h17s3 0 3 3v-1c0-3-3-3-3-3H24c-1 0-2.12-3-3.94-3z"/>
</svg>
"""


def emit_icon_themes(tokens: dict[str, Any], dist_dir: Path, root_dir: Path) -> list[Path]:
    """Emit self-contained Alistair-Graphite & Alistair-Moss icon themes + hicolor Kickoff icons."""
    written: list[Path] = []

    # 1. Standalone Kickoff icons in hicolor
    hicolor_apps = dist_dir / "icons" / "hicolor" / "scalable" / "apps"
    hicolor_apps.mkdir(parents=True, exist_ok=True)
    for dst_name, src_name in (
        ("alistair-start.svg", "alistair-logo-symbolic.svg"),
        ("alistair-start-graphite.svg", "alistair-logo.svg"),
        ("alistair-start-moss.svg", "alistair-logo-moss.svg"),
    ):
        src = root_dir / "src" / "logo" / src_name
        if src.exists():
            dst = hicolor_apps / dst_name
            shutil.copy2(src, dst)
            written.append(dst)

    # 2. Per-flavor self-contained inheriting icon themes
    for key, flavor in tokens["flavors"].items():
        icon_theme_id = f"Alistair-{key.capitalize()}"
        name = flavor["name"]
        palette = FLAVOR_ICON_PALETTES[key]

        ic_dir = dist_dir / "icons" / icon_theme_id
        places_dir = ic_dir / "places" / "scalable"
        apps_dir = ic_dir / "apps" / "scalable"
        places_dir.mkdir(parents=True, exist_ok=True)
        apps_dir.mkdir(parents=True, exist_ok=True)

        index_theme = f"""[Icon Theme]
Name={name}
Comment=Self-contained {name} launcher, Dolphin, and folder icons inheriting Papirus-Dark
Inherits=Papirus-Dark,Papirus,breeze-dark,hicolor
Example=folder
FollowsColorScheme=true
Directories=places/scalable,apps/scalable

[places/scalable]
Context=Places
Size=48
MinSize=16
MaxSize=512
Type=Scalable

[apps/scalable]
Context=Applications
Size=48
MinSize=16
MaxSize=512
Type=Scalable
"""
        idx_path = ic_dir / "index.theme"
        idx_path.write_text(index_theme, encoding="utf-8")
        written.append(idx_path)

        # Kickoff brand mark (Horns & Hex Ring)
        logo_src = root_dir / "src" / "logo" / ("alistair-logo-moss.svg" if key == "moss" else "alistair-logo.svg")
        for s_name in START_ICON_NAMES:
            dst = places_dir / s_name
            shutil.copy2(logo_src, dst)
            written.append(dst)

        # All standard KDE / Dolphin folder icons
        for fname, glyph_key in FOLDER_ICON_MAP.items():
            dst = places_dir / fname
            dst.write_text(_folder_svg(palette, glyph_key), encoding="utf-8")
            written.append(dst)

        # Dolphin app icon (`org.kde.dolphin` + `dolphin`)
        dolphin_svg = _dolphin_app_svg(palette)
        for app_name in ("org.kde.dolphin.svg", "dolphin.svg"):
            dst = apps_dir / app_name
            dst.write_text(dolphin_svg, encoding="utf-8")
            written.append(dst)

    return written
