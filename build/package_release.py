#!/usr/bin/env python3
"""Release & KDE Store Packager for Alistair KDE Plasma 6 Theme.

Builds, validates, and bundles:
  1. `release/kde-store/*-v<version>.tgz` -> Pling-safe single-extension `.tgz` category archives
     (avoids Pling's duplicate-name `.tar-<timestamp>.gz` bug that breaks `kpackagetool6`)
  2. `release/alistair-kde-v<version>.tar.gz` -> Complete GitHub Release bundle (with install.sh / uninstall.sh)
  3. `release/SHA256SUMS.txt` -> Checksums for every release archive
  4. `release/kde-store-manifest.json` -> Mapping of every archive to its KDE Store product URL
"""

from __future__ import annotations

import hashlib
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
GITHUB_REPO = "andrifann/Alistair"


def _make_tarball(out_path: Path, entries: list[tuple[Path, str]]) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out_path, "w:gz") as tf:
        for src, arcname in entries:
            if src.exists():
                tf.add(src, arcname=arcname)
    return out_path


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    # 1. Deterministic build + full validation gate
    subprocess.run([sys.executable, str(ROOT / "build" / "generate.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "build" / "validate.py")], check=True)

    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    ver = tokens["meta"]["version"]
    kde_store = tokens["meta"].get("kdeStore", {})
    flavor_store = kde_store.get("flavors", {})

    if RELEASE_DIR.exists():
        shutil.rmtree(RELEASE_DIR)
    store_dir = RELEASE_DIR / "kde-store"
    store_dir.mkdir(parents=True, exist_ok=True)

    archives: list[Path] = []
    manifest: list[dict[str, str]] = []

    def add_store_pkg(filename: str, entries: list[tuple[Path, str]], product_id: str | None) -> None:
        out = _make_tarball(store_dir / filename, entries)
        archives.append(out)
        manifest.append(
            {
                "archive": filename,
                "version": ver,
                "kdeStoreId": product_id or "",
                "kdeStoreUrl": f"https://store.kde.org/p/{product_id}/" if product_id else "",
                "githubLatestUrl": f"https://github.com/{GITHUB_REPO}/releases/latest/download/{filename}",
            }
        )

    # --- KDE Store individual category archives (versioned .tgz: single dot avoids Pling .tar-TS.gz mangling) ---
    for key in ("graphite", "moss"):
        lnf_id = f"org.alistair.{key}"
        add_store_pkg(
            f"alistair-global-theme-{key}-v{ver}.tgz",
            [(DIST_DIR / "plasma" / "look-and-feel" / lnf_id, lnf_id)],
            flavor_store.get(key, {}).get("globalTheme"),
        )

    add_store_pkg(
        f"alistair-plasma-style-v{ver}.tgz",
        [(DIST_DIR / "plasma" / "desktoptheme" / "alistair", "alistair")],
        kde_store.get("plasmaStyle"),
    )

    add_store_pkg(
        f"alistair-color-schemes-v{ver}.tgz",
        [
            (DIST_DIR / "color-schemes" / "AlistairGraphite.colors", "AlistairGraphite.colors"),
            (DIST_DIR / "color-schemes" / "AlistairMoss.colors", "AlistairMoss.colors"),
        ],
        kde_store.get("colorSchemes"),
    )

    for key in ("graphite", "moss"):
        kebab = f"alistair-{key}"
        add_store_pkg(
            f"alistair-aurorae-{key}-v{ver}.tgz",
            [(DIST_DIR / "aurorae" / "themes" / kebab, kebab)],
            flavor_store.get(key, {}).get("aurorae"),
        )

    for key in ("graphite", "moss"):
        ic_id = f"Alistair-{key.capitalize()}"
        add_store_pkg(
            f"alistair-icons-{key}-v{ver}.tgz",
            [(DIST_DIR / "icons" / ic_id, ic_id)],
            flavor_store.get(key, {}).get("icons"),
        )

    for key, flavor_id in (("graphite", "AlistairGraphite"), ("moss", "AlistairMoss")):
        add_store_pkg(
            f"alistair-wallpaper-{key}-v{ver}.tgz",
            [(DIST_DIR / "wallpapers" / flavor_id, flavor_id)],
            flavor_store.get(key, {}).get("wallpaper"),
        )

    for key in ("graphite", "moss"):
        kebab = f"alistair-{key}"
        add_store_pkg(
            f"alistair-sddm-{key}-v{ver}.tgz",
            [(DIST_DIR / "sddm" / "themes" / kebab, kebab)],
            flavor_store.get(key, {}).get("sddm"),
        )

    add_store_pkg(
        f"alistair-konsole-v{ver}.tgz",
        [(DIST_DIR / "konsole", "konsole")],
        kde_store.get("konsole"),
    )

    for key in ("graphite", "moss"):
        kebab = f"alistair-{key}"
        add_store_pkg(
            f"alistair-yakuake-{key}-v{ver}.tgz",
            [(DIST_DIR / "yakuake" / "skins" / kebab, kebab)],
            flavor_store.get(key, {}).get("yakuake"),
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

    # --- Checksums & KDE Store Manifest ---
    checksum_lines = [f"{_sha256(a)}  {a.name}" for a in sorted(archives, key=lambda p: p.name)]
    (RELEASE_DIR / "SHA256SUMS.txt").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    (RELEASE_DIR / "kde-store-manifest.json").write_text(
        json.dumps({"version": ver, "packages": manifest}, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"\n✓ Packaged {len(archives)} release archives (+ SHA256SUMS.txt & manifest) in {RELEASE_DIR.relative_to(ROOT)}/:")
    for a in archives:
        size_kb = max(1, a.stat().st_size // 1024)
        print(f"  • {a.relative_to(ROOT)} ({size_kb} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
