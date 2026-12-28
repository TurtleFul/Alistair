#!/usr/bin/env python3
"""Release & KDE Store Packager for Alistair KDE Plasma 6 Theme.

Builds, validates, and bundles:
  1. `release/kde-store/*.tar.gz` -> Individual category archives ready for store.kde.org / pling.com
  2. `release/alistair-kde-v<version>.tar.gz` -> Complete GitHub Release tarball (with install.sh / uninstall.sh)
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "tokens" / "tokens.json"
DIST_DIR = ROOT / "dist"
RELEASE_DIR = ROOT / "release"


def _make_tarball(out_path: Path, entries: list[tuple[Path, str]]) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out_path, "w:gz") as tf:
        for src, arcname in entries:
            if src.exists():
                tf.add(src, arcname=arcname)
    return out_path


def main() -> int:
    # 1. Deterministic build + full validation gate
    subprocess.run([sys.executable, str(ROOT / "build" / "generate.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "build" / "validate.py")], check=True)

    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    ver = tokens["meta"]["version"]

    if RELEASE_DIR.exists():
        shutil.rmtree(RELEASE_DIR)
    store_dir = RELEASE_DIR / "kde-store"
    store_dir.mkdir(parents=True, exist_ok=True)

    archives: list[Path] = []

    # --- KDE Store individual category archives ---
    # Global Themes (Look & Feel)
    for key in ("graphite", "moss"):
        lnf_id = f"org.alistair.{key}"
        archives.append(
            _make_tarball(
                store_dir / f"alistair-global-theme-{key}-v{ver}.tar.gz",
                [(DIST_DIR / "plasma" / "look-and-feel" / lnf_id, lnf_id)],
            )
        )

    # Plasma Desktop Theme
    archives.append(
        _make_tarball(
            store_dir / f"alistair-plasma-style-v{ver}.tar.gz",
            [(DIST_DIR / "plasma" / "desktoptheme" / "alistair", "alistair")],
        )
    )

    # Color Schemes
    archives.append(
        _make_tarball(
            store_dir / f"alistair-color-schemes-v{ver}.tar.gz",
            [
                (DIST_DIR / "color-schemes" / "AlistairGraphite.colors", "AlistairGraphite.colors"),
                (DIST_DIR / "color-schemes" / "AlistairMoss.colors", "AlistairMoss.colors"),
            ],
        )
    )

    # Aurorae Window Decorations
    for key in ("graphite", "moss"):
        kebab = f"alistair-{key}"
        archives.append(
            _make_tarball(
                store_dir / f"alistair-aurorae-{key}-v{ver}.tar.gz",
                [(DIST_DIR / "aurorae" / "themes" / kebab, kebab)],
            )
        )

    # Self-contained Icon Overlay Themes
    for key in ("graphite", "moss"):
        ic_id = f"Alistair-{key.capitalize()}"
        archives.append(
            _make_tarball(
                store_dir / f"alistair-icons-{key}-v{ver}.tar.gz",
                [(DIST_DIR / "icons" / ic_id, ic_id)],
            )
        )

    # Wallpapers
    for key, flavor_id in (("graphite", "AlistairGraphite"), ("moss", "AlistairMoss")):
        archives.append(
            _make_tarball(
                store_dir / f"alistair-wallpaper-{key}-v{ver}.tar.gz",
                [(DIST_DIR / "wallpapers" / flavor_id, flavor_id)],
            )
        )

    # SDDM Qt6 Login Themes
    for key in ("graphite", "moss"):
        kebab = f"alistair-{key}"
        archives.append(
            _make_tarball(
                store_dir / f"alistair-sddm-{key}-v{ver}.tar.gz",
                [(DIST_DIR / "sddm" / "themes" / kebab, kebab)],
            )
        )

    # Konsole Color Schemes & Profiles
    archives.append(
        _make_tarball(
            store_dir / f"alistair-konsole-v{ver}.tar.gz",
            [(DIST_DIR / "konsole", "konsole")],
        )
    )

    # Yakuake Skins
    for key in ("graphite", "moss"):
        kebab = f"alistair-{key}"
        archives.append(
            _make_tarball(
                store_dir / f"alistair-yakuake-{key}-v{ver}.tar.gz",
                [(DIST_DIR / "yakuake" / "skins" / kebab, kebab)],
            )
        )

    # --- Full GitHub Release Bundle ---
    bundle_root = f"alistair-kde-v{ver}"
    bundle_entries: list[tuple[Path, str]] = [
        (DIST_DIR, f"{bundle_root}/dist"),
        (ROOT / "install.sh", f"{bundle_root}/install.sh"),
        (ROOT / "uninstall.sh", f"{bundle_root}/uninstall.sh"),
        (ROOT / "README.md", f"{bundle_root}/README.md"),
        (ROOT / "LICENSE", f"{bundle_root}/LICENSE"),
        (ROOT / "tokens" / "tokens.json", f"{bundle_root}/tokens/tokens.json"),
    ]
    archives.append(_make_tarball(RELEASE_DIR / f"{bundle_root}.tar.gz", bundle_entries))

    print(f"\n✓ Packaged {len(archives)} release archives in {RELEASE_DIR.relative_to(ROOT)}/:")
    for a in archives:
        size_kb = max(1, a.stat().st_size // 1024)
        print(f"  • {a.relative_to(ROOT)} ({size_kb} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
