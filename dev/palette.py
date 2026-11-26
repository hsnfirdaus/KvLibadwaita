#!/usr/bin/env python3
"""KvLibadwaita palette tool.

This is the single source of truth for the libadwaita 1.10 colors used by the
theme.  It can:

  * regenerate the light and dark SVG/kvconfig colors from the palette below
  * recolor an installed theme with one of GNOME's accent colors

Usage:
  python3 dev/palette.py generate
  python3 dev/palette.py accent --dest DIR --name orange
  python3 dev/palette.py focus --dest DIR --mode none|ring
  python3 dev/palette.py list-accents

`generate` updates the color tokens in the SVGs and kvconfigs.  Widget
geometry (frame widths / corner radii) lives in the kvconfig and is edited
directly.  The KDE color schemes in src/Colors are hand-maintained; the
`accent` command recolors them together with the installed theme.

The theme is authored against libadwaita 1.10.0:
  https://gitlab.gnome.org/GNOME/libadwaita/-/blob/1.10.0/src/stylesheet/_colors.scss
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "KvLibadwaita"
LIGHT_SVG = SRC / "KvLibadwaita.svg"
DARK_SVG = SRC / "KvLibadwaitaDark.svg"
LIGHT_KVCONFIG = SRC / "KvLibadwaita.kvconfig"
DARK_KVCONFIG = SRC / "KvLibadwaitaDark.kvconfig"
COLORS_DIR = ROOT / "src" / "Colors"


# ---------------------------------------------------------------------------
# libadwaita 1.10 palette
# ---------------------------------------------------------------------------

LIGHT = {
    "window": "#fafafb",
    "view": "#ffffff",
    "headerbar": "#ffffff",
    "sidebar": "#ebebed",
    "secondary_sidebar": "#f3f3f5",
    "popover": "#ffffff",
    "dialog": "#fafafb",
    "card": "#ffffff",
    "thumbnail": "#ffffff",
    "fg": "#333338",
    "fg_dim": "#969699",
    "accent": "#3584e4",
    "accent_fg": "#ffffff",
    "accent_standalone": "#0461be",
    "button": "#e6e6e7",
    "button_hover": "#dcdcde",
    "button_active": "#bebec0",
    "button_checked_hover": "#b4b4b6",
    "button_checked_active": "#aaaaad",
    "entry": "#e6e6e7",
    "trough": "#e0e0e1",
    "scrollbar": "#d6d6d7",
    "scrollbar_hover": "#adadaf",
    "scrollbar_active": "#858587",
    "header_hover": "#ececed",
    "header_selected": "#e6e6e7",
    "header_active": "#dededf",
    "view_hover": "#f1f1f1",
    "view_selected": "#ebebeb",
    "view_active": "#dededf",
    "menu_hover": "#ebebeb",
    "popover_hover": "#e6e6e7",
    "tick": "#8f8f91",
    "destructive": "#e01b24",
    "warning": "#e5a50a",
    "success": "#2ec27e",
}

DARK = {
    "window": "#222226",
    "view": "#1d1d20",
    "headerbar": "#2e2e32",
    "sidebar": "#2e2e32",
    "secondary_sidebar": "#28282c",
    "popover": "#36363a",
    "dialog": "#36363a",
    "card": "#343438",
    "thumbnail": "#39393d",
    "fg": "#ffffff",
    "fg_dim": "#909092",
    "accent": "#3584e4",
    "accent_fg": "#ffffff",
    "accent_standalone": "#81d0ff",
    "button": "#38383c",
    "button_hover": "#434347",
    "button_active": "#646467",
    "button_checked_hover": "#6f6f72",
    "button_checked_active": "#7a7a7d",
    "entry": "#38383c",
    "trough": "#3f3f41",
    "scrollbar": "#4a4a4d",
    "scrollbar_hover": "#777779",
    "scrollbar_active": "#a5a5a6",
    "header_hover": "#3d3d3f",
    "header_selected": "#434346",
    "header_active": "#4f4f53",
    "view_hover": "#2d2d30",
    "view_selected": "#343436",
    "view_active": "#414144",
    "menu_hover": "#4a4a4d",
    "popover_hover": "#4a4a4d",
    "tick": "#9c9c9d",
    "destructive": "#ff7b63",
    "warning": "#cd9309",
    "success": "#26a269",
}


# GNOME's org.gnome.desktop.interface accent-color values.  "bg" is
# accent_bg_color; the other two are GTK's computed standalone accent_color
# (oklab min/max lightness) used for links and focus rings.
ACCENTS = {
    "blue":   {"bg": "#3584e4", "light": "#0461be", "dark": "#81d0ff"},
    "teal":   {"bg": "#2190a4", "light": "#007184", "dark": "#7bdff4"},
    "green":  {"bg": "#3a944a", "light": "#15772e", "dark": "#8de698"},
    "yellow": {"bg": "#c88800", "light": "#905300", "dark": "#ffc057"},
    "orange": {"bg": "#ed5b00", "light": "#b62200", "dark": "#ff9c5b"},
    "red":    {"bg": "#e62d42", "light": "#c00023", "dark": "#ff888c"},
    "pink":   {"bg": "#d56199", "light": "#a2326c", "dark": "#ffa0d8"},
    "purple": {"bg": "#9141ac", "light": "#8939a4", "dark": "#fba7ff"},
    "slate":  {"bg": "#6f8396", "light": "#526678", "dark": "#bbd1e5"},
}


# ---------------------------------------------------------------------------
# SVG recoloring
# ---------------------------------------------------------------------------

# These maps only touch fill colors.  Text colors, masks and Kvantum's magic
# shadow-hint color (#b74aff) are deliberately left alone.
LIGHT_GLOBAL = {
    "#ebebed": "#e6e6e7",  # button / entry / selected tab
    "#cfcfcf": "#dcdcde",  # button hover
    "#a9a9a9": "#bebec0",  # button active
    "#b3b3b3": "#bebec0",  # button checked
    "#e6e6e6": "#ececed",  # header hover
    "#bfbfbf": "#dededf",  # view active
    "#bdbdbd": "#e0e0e1",  # check border
    "#b0b0b0": "#d2d2d3",  # check border (hover/focus)
    "#4990e7": "#3584e4",  # focus ring
    "#3c84f7": "#3584e4",  # menu tear-off
    "#4285f4": "#3584e4",  # pressed window control
    "#f04a50": "#e01b24",  # destructive window control
    "#81abdf": "#8eb5e6",  # entry focus border
    "#5a5a5a": "#8f8f91",  # ticks
    "#444444": "#333338",  # tab close
    "#333333": "#333338",  # tab close (focused)
    "#f2ffff": "#ffffff",  # check mark
    "#f9ffff": "#ffffff",  # check mark
    "#989898": "#d6d6d7",  # (overridden by style, kept in sync)
    "#c1c1c1": "#adadaf",  # (overridden by style, kept in sync)
    "#a6a6a6": "#858587",  # scrollbar active
}

DARK_GLOBAL = {
    "#2c2c2c": "#222226",  # window / dock
    "#444444": "#38383c",  # button normal / header pressed
    "#414141": "#38383c",  # button normal
    "#4f4f4f": "#434347",  # button hover
    "#797979": "#646467",  # button active
    "#6e6e6e": "#646467",  # button checked
    "#616161": "#3f3f41",  # trough / view active
    "#4b4b4b": "#343436",  # view selected
    "#3d3d3d": "#2d2d30",  # view hover
    "#707070": "#a5a5a6",  # scrollbar active
    "#404040": "#3f3f41",  # check border
    "#4990e7": "#3584e4",  # focus ring
    "#f2ffff": "#ffffff",  # check mark
    "#587392": "#5d849e",  # entry focus border
    "#f04a50": "#ff7b63",  # destructive window control
    "#4285f4": "#3584e4",  # pressed window control
    "#dfdfdf": "#9c9c9d",  # dim fg
    "#5a5a5a": "#9c9c9d",  # ticks
    "#acb1bc": "#9c9c9d",  # splitter grip
    "#5a616e": "#6f6f72",  # splitter grip (focused)
    "#646464": "#9c9c9d",  # menu tear-off
    "#989898": "#4a4a4d",  # (overridden by style, kept in sync)
    "#c1c1c1": "#777779",  # (overridden by style, kept in sync)
}

# Element-specific overrides.  The longest matching prefix wins, so
# "checkbox-focused" beats "checkbox".  Each value is {old_fill: new_fill}.
OVERRIDES_LIGHT = {
    "window-normal-inactive": {"#ffffff": "#fafafb"},

    "itemview-toggled": {"#ebebed": "#ebebeb"},
    "itemview-focused": {"#ffffff": "#f1f1f1"},

    "menubaritem-pressed": {"#ebebed": "#dededf"},
    "tbutton-pressed": {"#ebebed": "#dededf"},

    "scrollbarslider-normal": {"#ebebed": "#d6d6d7", "#989898": "#d6d6d7"},
    "scrollbarslider-focused": {"#ebebed": "#adadaf", "#c1c1c1": "#adadaf"},
    "scrollbarslider-pressed": {"#a6a6a6": "#858587", "#c1c1c1": "#858587"},

    "mdi-close-focused": {"#f04a50": "#e01b24"},
    "mdi-minimize-focused": {"#f04a50": "#000006"},
    "mdi-maximize-focused": {"#f04a50": "#000006"},
    "mdi-restore-focused": {"#f04a50": "#000006"},
    "mdi-close-pressed": {"#4285f4": "#c01c28"},
    "mdi-minimize-pressed": {"#4285f4": "#000006"},
    "mdi-maximize-pressed": {"#4285f4": "#000006"},
    "mdi-restore-pressed": {"#4285f4": "#000006"},

    "tarrow-right-disabled": {"#ebebed": "#b0b0b3"},
    "tarrow-left-disabled": {"#ebebed": "#b0b0b3"},
    "tarrow-up-disabled": {"#ebebed": "#b0b0b3"},
    "tarrow-down-disabled": {"#ebebed": "#b0b0b3"},
}

OVERRIDES_DARK = {
    "window-normal-inactive": {"#1d1d20": "#222226"},
    "window-normal": {"#1d1d20": "#222226"},
    "titlebar-normal": {"#1d1d20": "#2e2e32", "#2c2c2c": "#2e2e32"},
    "titlebar-focused": {"#222226": "#2e2e32"},

    "menubar-normal-inactive": {"#1d1d20": "#222226", "#222226": "#222226"},

    "menu-normal": {"#2e2e32": "#36363a"},
    "menu-shadow": {"#2e2e32": "#36363a"},
    "menu-checkbox": {"#1d1d20": "#36363a"},
    "menu-radio": {"#1d1d20": "#36363a"},

    "lineedit-normal": {"#2e2e32": "#38383c"},
    "lineedit-focused": {"#2e2e32": "#38383c", "#587392": "#5d849e"},
    "combo-normal": {"#2e2e32": "#38383c"},
    "combo-focused": {"#2e2e32": "#38383c"},

    "tbutton-normal": {"#414141": "#2e2e32"},
    "tbutton-pressed": {"#444444": "#4f4f53"},
    "tbutton-toggled": {"#4b4b4b": "#434346"},

    "menubaritem-focused": {"#414141": "#3d3d3f"},
    "menubaritem-pressed": {"#444444": "#4f4f53"},
    "menubaritem-toggled": {"#4b4b4b": "#434346"},

    "tab-focused": {"#414141": "#3d3d3f"},
    "tab-toggled": {"#444444": "#434346"},

    "itemview-pressed": {"#616161": "#414144"},
    "itemview-toggled": {"#4b4b4b": "#343436"},
    "itemview-focused": {"#3d3d3d": "#2d2d30"},

    "progress-normal": {"#616161": "#3f3f41"},
    "progress-pattern-disabled": {"#2e2e32": "#2b5b96"},

    "scrollbarslider-normal": {"#4b4b4b": "#4a4a4d", "#989898": "#4a4a4d"},
    "scrollbarslider-focused": {"#4b4b4b": "#777779", "#c1c1c1": "#777779"},
    "scrollbarslider-pressed": {"#707070": "#a5a5a6", "#c1c1c1": "#a5a5a6"},

    "checkbox-focused": {"#4b4b4b": "#4a4a4d"},
    "radio-focused": {"#4b4b4b": "#4a4a4d"},

    "slidercursor": {"#2c2c2c": "#d2d2d2"},

    "tab-close-normal": {"#dfdfdf": "#ffffff"},
    "menuitem-tearoff-normal": {"#646464": "#9c9c9d"},
    "arrow-menu-normal": {"#dfdfdf": "#ffffff"},

    "dock-normal": {"#2c2c2c": "#222226"},
    "dock-focused": {"#2c2c2c": "#222226"},

    "mdi-close-focused": {"#f04a50": "#ff7b63"},
    "mdi-minimize-focused": {"#f04a50": "#ffffff"},
    "mdi-maximize-focused": {"#f04a50": "#ffffff"},
    "mdi-restore-focused": {"#f04a50": "#ffffff"},
    "mdi-close-pressed": {"#4285f4": "#ff938c"},
    "mdi-minimize-pressed": {"#4285f4": "#ffffff"},
    "mdi-maximize-pressed": {"#4285f4": "#ffffff"},
    "mdi-restore-pressed": {"#4285f4": "#ffffff"},

    "tarrow-right-disabled": {"#dfdfdf": "#6f6f72"},
    "tarrow-left-disabled": {"#dfdfdf": "#6f6f72"},
    "tarrow-up-disabled": {"#dfdfdf": "#6f6f72"},
    "tarrow-down-disabled": {"#dfdfdf": "#6f6f72"},
}


def _matching_override(element_id: str, overrides: dict) -> dict:
    best = None
    for prefix, mapping in overrides.items():
        if element_id == prefix or element_id.startswith(prefix + "-"):
            if best is None or len(prefix) > len(best[0]):
                best = (prefix, mapping)
    return best[1] if best else {}


FILL_RE = re.compile(r'(?P<prefix>\bfill\s*[:=]\s*["\']?)(?P<color>#[0-9a-fA-F]{6,8})')


def _replace_fills(text: str, mapping: dict) -> str:
    lowered = {k.lower(): v for k, v in mapping.items()}

    def repl(match: re.Match) -> str:
        original = match.group("color")
        new = lowered.get(original.lower())
        return match.group("prefix") + (new if new else original)

    return FILL_RE.sub(repl, text)


def _special_svg_edits(variant: str, element_id: str, text: str) -> str:
    if variant == "light":
        if element_id.startswith("progress-normal"):
            text = text.replace('opacity=".25"', 'opacity=".12"')
        if element_id.startswith("slider-normal"):
            text = text.replace('opacity=".25"', 'opacity=".12"')
        if element_id.startswith("progress-pattern-disabled"):
            text = text.replace('opacity=".12"', 'fill="#3584e4" opacity=".4"')
        if element_id.startswith("combo-focused"):
            text = text.replace(
                "opacity:0.15;fill:#000006", "opacity:1;fill:#8eb5e6"
            )
        if element_id == "expand-progress-normal":
            text = text.replace(
                "opacity:0.25;fill:#ffffff", "fill:#000006;opacity:0.12"
            )
        if element_id.startswith("focus-"):
            text = text.replace(
                "opacity:0.1;fill:#000006", "opacity:0.5;fill:#0461be"
            )
    elif variant == "dark":
        if element_id.startswith("slider-normal"):
            text = text.replace('opacity=".25"', 'fill="#3f3f41"')
        if element_id.startswith("combo-focused"):
            text = text.replace(
                "opacity:0.15;fill:#ffffff", "opacity:1;fill:#5d849e"
            )
        if element_id == "expand-progress-normal":
            text = text.replace(
                "fill:#ffffff;opacity:0.25", "fill:#3f3f41;opacity:1"
            )
        if element_id.startswith("focus-"):
            text = text.replace(
                "fill:#ffffff;opacity:0.1", "fill:#81d0ff;opacity:0.5"
            )

    if element_id.startswith("checkbox") or element_id.startswith("menu-checkbox"):
        text = text.replace('ry="4"', 'ry="6"')

    return text


def _svg_regions(svg_text: str) -> list[tuple[str, int, int]]:
    """Return (id, start, end) spans for every top-level SVG element."""
    root = ET.fromstring(svg_text)
    ids = []
    for child in root:
        if child.tag.split("}")[-1] in ("namedview", "defs", "metadata"):
            continue
        element_id = child.get("id")
        if element_id:
            ids.append(element_id)

    starts = []
    for element_id in ids:
        pattern = re.compile(r'\bid="%s"' % re.escape(element_id))
        matches = list(pattern.finditer(svg_text))
        if not matches:
            raise SystemExit(f"could not find element id {element_id!r}")
        if len(matches) > 1:
            raise SystemExit(f"element id {element_id!r} is not unique")
        start = svg_text.rfind("<", 0, matches[0].start())
        if start < 0:
            raise SystemExit(f"could not find tag start for {element_id!r}")
        starts.append((start, element_id))

    starts.sort()
    regions = []
    for index, (start, element_id) in enumerate(starts):
        end = starts[index + 1][0] if index + 1 < len(starts) else len(svg_text)
        regions.append((element_id, start, end))
    return regions


def recolor_svg(path: Path, variant: str) -> bool:
    on_disk = path.read_text(encoding="utf-8")
    original = on_disk
    if variant == "light":
        # Unused Inkscape palette entry; keep it on the accent for the
        # accent-recolor step.
        original = original.replace("#3c84f7", "#3584e4")
    global_map = LIGHT_GLOBAL if variant == "light" else DARK_GLOBAL
    overrides = OVERRIDES_LIGHT if variant == "light" else OVERRIDES_DARK

    regions = _svg_regions(original)
    out = []
    cursor = 0
    for element_id, start, end in regions:
        out.append(original[cursor:start])
        text = original[start:end]
        text = _special_svg_edits(variant, element_id, text)
        mapping = dict(global_map)
        mapping.update(_matching_override(element_id, overrides))
        out.append(_replace_fills(text, mapping))
        cursor = end
    out.append(original[cursor:])
    updated = "".join(out)

    if updated != on_disk:
        path.write_text(updated, encoding="utf-8")
    return updated != on_disk


# ---------------------------------------------------------------------------
# kvconfig recoloring
# ---------------------------------------------------------------------------

LIGHT_KVCONFIG_MAP = {
    "#F5F5F5": "#fafafb",
    "#f8f8f8": "#f7f7f8",
    "#f2f2f4": "#e6e6e7",
    "#c8c8c8": "#d0d0d2",
    "#3c84f7": "#3584e4",
    "#44444474": "#969699",
    "#444444": "#333338",
    "#333333": "#333338",
    "#424242": "#333338",
    "#efefef": "#ffffff",
    "#0057AE": "#0461be",
    "#E040FB": "#0d58a3",
}

DARK_KVCONFIG_MAP = {
    "#2c2c2c": "#222226",
    "#2e2e2e": "#28282c",
    "#4d4d4d": "#38383c",
    "#535353": "#4a4a4e",
    "#474747": "#3a3a3e",
    "#282828": "#17171a",
    "#323232": "#2e2e32",
    "#dfdfdf": "#ffffff",
    "#dedede": "#ffffff",
    "#696969": "#909092",
    "#787878": "#909092",
    "#efefef": "#ffffff",
    "#0057AE": "#81d0ff",
    "#E040FB": "#9ad9ff",
}

HEX_RE = re.compile(r"#[0-9a-fA-F]{6,8}")


def _replace_hex_tokens(text: str, mapping: dict) -> str:
    lowered = {k.lower(): v for k, v in mapping.items()}

    def repl(match: re.Match) -> str:
        original = match.group(0)
        return lowered.get(original.lower(), original)

    return HEX_RE.sub(repl, text)


def recolor_kvconfig(path: Path, variant: str) -> bool:
    original = path.read_text(encoding="utf-8")
    mapping = LIGHT_KVCONFIG_MAP if variant == "light" else DARK_KVCONFIG_MAP
    updated = _replace_hex_tokens(original, mapping)

    if variant == "light":
        # These roles need white text on top of the accent.
        updated = updated.replace(
            "highlight.text.color=#333338", "highlight.text.color=#ffffff"
        )
        updated = updated.replace(
            "progress.indicator.text.color=#ffffff",
            "progress.indicator.text.color=#8f8f91",
        )
        # A checked button keeps the normal foreground in Adwaita; its
        # background is a subtle gray, not the accent color.
        updated = updated.replace(
            "text.toggle.color=white", "text.toggle.color=#333338"
        )
    else:
        # "base" is the view background, not the window background.
        updated = updated.replace("base.color=#222226", "base.color=#1d1d20")
        updated = updated.replace(
            "progress.indicator.text.color=#ffffff",
            "progress.indicator.text.color=#9c9c9d",
        )

    if updated != original:
        path.write_text(updated, encoding="utf-8")
    return updated != original


# ---------------------------------------------------------------------------
# Accent recoloring (for install.sh)
# ---------------------------------------------------------------------------

def _hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def _rgb_to_hex(rgb) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c))) for c in rgb)


def _mix(a: str, b: str, amount: float) -> str:
    """Mix two hex colors in sRGB; amount is the weight of the first color."""
    ar, ag, ab = _hex_to_rgb(a)
    br, bg, bb = _hex_to_rgb(b)
    return _rgb_to_hex((
        ar * amount + br * (1 - amount),
        ag * amount + bg * (1 - amount),
        ab * amount + bb * (1 - amount),
    ))


def _accent_replacements(name: str) -> dict[str, str]:
    accent = ACCENTS[name]
    bg = accent["bg"]
    light = accent["light"]
    dark = accent["dark"]
    return {
        # base (blue) -> target
        "#3584e4": bg,
        "#0461be": light,
        "#81d0ff": dark,
        # derived accent shades used by the SVG/kvconfig
        "#8eb5e6": _mix(bg, LIGHT["entry"], 0.5),       # light entry focus ring
        "#5d849e": _mix(dark, DARK["entry"], 0.5),      # dark entry focus ring
        "#aecef4": _mix(bg, "#ffffff", 0.4),            # light disabled progress
        "#2b5b96": _mix(bg, DARK["view"], 0.6),         # dark disabled progress
        "#0d58a3": _mix(light, LIGHT["fg"], 0.8),       # light visited link
        "#9ad9ff": _mix(dark, "#ffffff", 0.8),          # dark visited link
        "#cce0f8": _mix(bg, "#ffffff", 0.25),           # light selection alternate
    }


def _rbg(value: str) -> str:
    return ",".join(str(c) for c in _hex_to_rgb(value))


def _accent_rgb_replacements(name: str) -> dict[str, str]:
    replacements = _accent_replacements(name)
    return {_rbg(old): _rbg(new) for old, new in replacements.items()}


def _accent_targets(dest: Path) -> list[Path]:
    """Return only the files that belong to KvLibadwaita.

    ``dest`` is normally the Kvantum themes directory (containing the
    KvLibadwaita folder and a Colors folder).  Passing the theme folder
    itself is also supported.
    """
    theme = dest / "KvLibadwaita"
    if theme.is_dir():
        targets = [p for p in theme.rglob("*") if p.is_file()]
        colors = dest / "Colors"
        if colors.is_dir():
            targets += [p for p in colors.glob("Libadwaita*.colors") if p.is_file()]
        return targets

    if any((dest / name).exists() for name in ("KvLibadwaita.svg", "KvLibadwaita.kvconfig")):
        return [p for p in dest.rglob("*") if p.is_file()]

    raise SystemExit(f"could not find KvLibadwaita in {dest}")


def apply_accent(dest: Path, name: str) -> None:
    if name not in ACCENTS:
        raise SystemExit(
            f"unknown accent {name!r}; choose from: {', '.join(sorted(ACCENTS))}"
        )

    hex_replacements = _accent_replacements(name)
    rgb_replacements = _accent_rgb_replacements(name)
    # Make sure 8-digit or other spellings of the base colors still match.
    hex_pattern = re.compile(r"#[0-9a-fA-F]{6,8}")
    lowered_hex = {k.lower(): v for k, v in hex_replacements.items()}

    def hex_repl(match: re.Match) -> str:
        return lowered_hex.get(match.group(0).lower(), match.group(0))

    def rgb_repl(match: re.Match) -> str:
        return rgb_replacements.get(match.group(0), match.group(0))

    rgb_pattern = re.compile(r"\b\d{1,3},\d{1,3},\d{1,3}\b")

    for path in _accent_targets(dest):
        if path.suffix.lower() not in (".svg", ".kvconfig", ".colors"):
            continue
        text = path.read_text(encoding="utf-8")
        new = hex_pattern.sub(hex_repl, text)
        if path.suffix.lower() == ".colors":
            new = rgb_pattern.sub(rgb_repl, new)
        if new != text:
            path.write_text(new, encoding="utf-8")


# ---------------------------------------------------------------------------
# Focus rectangle mode (install-time)
# ---------------------------------------------------------------------------

def apply_focus_mode(dest: Path, mode: str) -> None:
    """Enable or disable Kvantum's generic focus rectangle.

    ``none`` matches GNOME (no rectangle on mouse click).  ``ring`` keeps a
    solid accent focus ring, but Qt also draws it after a mouse click.
    """
    if mode not in ("none", "ring"):
        raise SystemExit(f"unknown focus mode {mode!r}; choose none or ring")

    theme = dest / "KvLibadwaita"
    configs = sorted(theme.glob("*.kvconfig")) if theme.is_dir() else sorted(dest.glob("*.kvconfig"))
    if not configs:
        raise SystemExit(f"could not find KvLibadwaita kvconfig files in {dest}")

    frame_value = "true" if mode == "ring" else "false"
    for path in configs:
        text = path.read_text(encoding="utf-8")
        match = re.search(r"\[Focus\]\n(?:.*\n)*?(?=\n\[|\Z)", text)
        if not match:
            continue
        block = match.group(0)
        if re.search(r"^frame=(?:true|false)$", block, re.M):
            block = re.sub(
                r"^frame=(?:true|false)$",
                f"frame={frame_value}",
                block,
                count=1,
                flags=re.M,
            )
        else:
            block = block.replace(
                "inherits=PanelButtonCommand",
                f"inherits=PanelButtonCommand\nframe={frame_value}",
                1,
            )
        if re.search(r"^frame\.patternsize=\d+$", block, re.M):
            block = re.sub(
                r"^frame\.patternsize=\d+$",
                "frame.patternsize=0",
                block,
                count=1,
                flags=re.M,
            )
        text = text[:match.start()] + block + text[match.end():]
        path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def cmd_generate(_args: argparse.Namespace) -> int:
    changed = []
    if recolor_svg(LIGHT_SVG, "light"):
        changed.append(LIGHT_SVG)
    if recolor_svg(DARK_SVG, "dark"):
        changed.append(DARK_SVG)
    if recolor_kvconfig(LIGHT_KVCONFIG, "light"):
        changed.append(LIGHT_KVCONFIG)
    if recolor_kvconfig(DARK_KVCONFIG, "dark"):
        changed.append(DARK_KVCONFIG)

    for path in changed:
        print(f"updated {path.relative_to(ROOT)}")
    if not changed:
        print("colors are already up to date")
    return 0


def cmd_accent(args: argparse.Namespace) -> int:
    dest = Path(args.dest).expanduser().resolve()
    if not dest.is_dir():
        raise SystemExit(f"destination is not a directory: {dest}")
    apply_accent(dest, args.name)
    print(f"applied the {args.name} accent to {dest}")
    return 0


def cmd_focus(args: argparse.Namespace) -> int:
    dest = Path(args.dest).expanduser().resolve()
    if not dest.is_dir():
        raise SystemExit(f"destination is not a directory: {dest}")
    apply_focus_mode(dest, args.mode)
    print(f"set focus mode to {args.mode} in {dest}")
    return 0


def cmd_list_accents(_args: argparse.Namespace) -> int:
    for name, values in ACCENTS.items():
        print(f"{name:7s} bg={values['bg']} light={values['light']} dark={values['dark']}")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    generate = sub.add_parser("generate", help="regenerate the theme colors")
    generate.set_defaults(func=cmd_generate)

    accent = sub.add_parser("accent", help="recolor an installed theme")
    accent.add_argument(
        "--dest",
        required=True,
        help="Kvantum themes directory (or the KvLibadwaita theme folder)",
    )
    accent.add_argument("--name", required=True, help="GNOME accent color name")
    accent.set_defaults(func=cmd_accent)

    focus = sub.add_parser("focus", help="set the generic focus rectangle mode")
    focus.add_argument(
        "--dest",
        required=True,
        help="Kvantum themes directory (or the KvLibadwaita theme folder)",
    )
    focus.add_argument(
        "--mode",
        required=True,
        choices=("none", "ring"),
        help="none disables the rectangle; ring keeps a solid accent focus ring",
    )
    focus.set_defaults(func=cmd_focus)

    list_accents = sub.add_parser("list-accents", help="show the accent table")
    list_accents.set_defaults(func=cmd_list_accents)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
