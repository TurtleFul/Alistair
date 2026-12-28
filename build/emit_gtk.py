"""Phase 7 Emitter: Lightweight GTK3 & GTK4 / Libadwaita Parity CSS.

Layers cleanly over KDE's `Breeze` GTK theme (`kde-gtk-config`) so GTK3, GTK4,
and Libadwaita apps match Alistair's matte dark surfaces, crisp 1px borders,
and minimal 4-6px corner rounding without breaking app layouts.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def emit_gtk_parity(tokens: dict[str, Any], dist_dir: Path) -> list[Path]:
    geo = tokens["geometry"]
    r_sm = geo["radius"]["sm"]
    r_md = geo["radius"]["md"]
    written: list[Path] = []

    for flavor in tokens["flavors"].values():
        c = flavor["colors"]
        s = c["surface"]
        t = c["text"]
        a = c["accent"]
        b = c["border"]
        sem = c["semantic"]

        base_dir = dist_dir / "gtk" / flavor["kebabId"]

        gtk4_css = f"""/* Alistair GTK4 / Libadwaita Parity — {flavor['name']} */
/* Auto-generated from tokens/tokens.json — do not edit directly. */

@define-color accent_color {a['primary']};
@define-color accent_bg_color {a['solid']};
@define-color accent_fg_color {t['onAccent']};

@define-color window_bg_color {s['window']};
@define-color window_fg_color {t['primary']};
@define-color view_bg_color {s['view']};
@define-color view_fg_color {t['primary']};
@define-color headerbar_bg_color {s['header']};
@define-color headerbar_fg_color {t['primary']};
@define-color headerbar_backdrop_color {s['headerInactive']};
@define-color headerbar_border_color {b['subtle']};
@define-color card_bg_color {s['elevated']};
@define-color card_fg_color {t['primary']};
@define-color dialog_bg_color {s['window']};
@define-color dialog_fg_color {t['primary']};
@define-color popover_bg_color {s['header']};
@define-color popover_fg_color {t['primary']};
@define-color sidebar_bg_color {s['window']};
@define-color sidebar_fg_color {t['secondary']};
@define-color sidebar_backdrop_color {s['windowAlt']};

@define-color success_color {sem['positive']};
@define-color warning_color {sem['neutral']};
@define-color error_color {sem['negative']};
@define-color destructive_color {sem['negative']};
@define-color destructive_bg_color {sem['negativeBg']};

/* Minimal Alistair rounding & crisp 1px borders */
window.csd, popover > contents, dialog {{
  border-radius: {r_md}px;
}}

button, entry, combobox > box > button {{
  border-radius: {r_sm}px;
}}

entry:focus-within {{
  outline: 1px solid {a['primary']};
}}
"""

        gtk3_css = f"""/* Alistair GTK3 Parity — {flavor['name']} */
/* Auto-generated from tokens/tokens.json — do not edit directly. */

@define-color theme_bg_color {s['window']};
@define-color theme_fg_color {t['primary']};
@define-color theme_base_color {s['view']};
@define-color theme_text_color {t['primary']};
@define-color theme_selected_bg_color {a['solid']};
@define-color theme_selected_fg_color {t['onAccent']};
@define-color insensitive_bg_color {s['windowAlt']};
@define-color insensitive_fg_color {t['disabled']};
@define-color borders {b['outer']};
@define-color unfocused_borders {b['subtle']};
@define-color success_color {sem['positive']};
@define-color warning_color {sem['neutral']};
@define-color error_color {sem['negative']};

button, entry {{
  border-radius: {r_sm}px;
}}

menu, popover, .csd.popup {{
  border-radius: {r_md}px;
  border: 1px solid {b['outer']};
}}
"""
        written.append(_write(base_dir / "gtk-4.0" / "gtk.css", gtk4_css))
        written.append(_write(base_dir / "gtk-3.0" / "gtk.css", gtk3_css))

    return written
