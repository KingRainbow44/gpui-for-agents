#!/usr/bin/env python3
"""gpui-taste tooling: deal a Kit ThemeSet, check one, lint GPUI sources for slop."""

import argparse
import colorsys
import hashlib
import json
import os
import random
import re
import shutil
import struct
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
LIB = SKILL / "library"
FONTS = SKILL / "fonts"
# The weights hierarchy.md asks of a UI face; a pairing with fewer says so in ui_weights.
RAMP = [400, 500, 600]
KINDS = ["editor", "library", "data", "utility", "creative", "comms", "personal", "game"]
ROLES = ["bg", "surface", "raised", "ink", "muted", "border", "accent", "accent_ink"]
DIALS = ["palette", "type", "radius", "density", "signature", "layout"]
STATUS = {
    "light": {"danger": "#B42318", "success": "#1B6E40", "warning": "#8F5400", "info": "#2F5FB3"},
    "dark": {"danger": "#FF7A6E", "success": "#5CCB8A", "warning": "#F5B14C", "info": "#7FA7F2"},
}
# Kit reads base.* as hues (Rating stars, match highlight, ColorPicker), so these never follow a palette.
BASE = {"light": {"yellow": "#CA8A04", "cyan": "#1F6F78", "magenta": "#B0305E"},
        "dark": {"yellow": "#FACC15", "cyan": "#6FC3CC", "magenta": "#F08CB0"}}
# Kit derives sm = radius/2 and xl = radius*2; only md and lg are in the file.
RADII = {"sharp": (2, 4), "soft": (6, 10), "round": (10, 16)}
RADIUS_BY_KIND = {
    "editor": {"sharp": 3, "soft": 2}, "data": {"sharp": 3, "soft": 2},
    "utility": {"soft": 3, "round": 1}, "library": {"soft": 3, "round": 1},
    "creative": {"sharp": 2, "soft": 1, "round": 2}, "comms": {"soft": 2, "round": 3},
    "personal": {"soft": 2, "round": 3}, "game": {"sharp": 3, "round": 1},
}
# Density is a component Size policy, not a theme value: Kit's font.size is the rem root.
DENSITY = {
    "compact": {"size": "small", "rows": "small", "note": "toolbars, tables and lists use .small(); forms stay medium"},
    "regular": {"size": "medium", "rows": "medium", "note": "Kit defaults everywhere"},
    "airy": {"size": "medium", "rows": "large", "note": "primary forms and lists use .large(); chrome stays medium"},
}
DENSITY_BY_KIND = {
    "editor": {"compact": 3, "regular": 1}, "data": {"compact": 2, "regular": 2},
    "utility": {"regular": 3, "compact": 1, "airy": 1}, "library": {"regular": 2, "airy": 2},
    "creative": {"compact": 1, "regular": 2}, "comms": {"regular": 3, "airy": 1},
    "personal": {"regular": 1, "airy": 3}, "game": {"regular": 2, "airy": 1},
}
SIGNATURES = {
    "ink-rule": {"editor": 3, "library": 2, "data": 2, "utility": 2, "comms": 2},
    "inverted-sidebar": {"data": 3, "comms": 2, "editor": 1, "game": 1},
    "numeral-display": {"data": 3, "personal": 2, "game": 1},
    "mono-labels": {"editor": 3, "data": 2, "creative": 1, "game": 2},
    "hard-shadow": {"creative": 3, "game": 2, "personal": 1},
    "oversized-title": {"library": 3, "personal": 3, "creative": 2},
    "stamp-badges": {"data": 2, "creative": 2, "utility": 1},
    "margin-notes": {"editor": 2, "library": 2, "comms": 2, "personal": 1},
    "folio-header": {"data": 2, "library": 2, "utility": 2, "personal": 1, "game": 1},
    "ledger-lines": {"data": 2, "personal": 2, "utility": 2, "comms": 1, "library": 1},
    "bracket-focus": {"creative": 2, "game": 2, "editor": 1, "data": 1},
}
LAYOUTS = {
    "rail-list-detail": {"comms": 3, "library": 2, "data": 1, "personal": 1},
    "sidebar-document": {"editor": 3, "library": 2, "personal": 1},
    "inspector-right": {"creative": 3, "editor": 1, "data": 1},
    "command-first": {"utility": 2, "editor": 2, "personal": 1, "game": 1},
    "table-with-drawer": {"data": 3, "utility": 1},
    "stacked-utility": {"utility": 3, "personal": 1},
    "timeline": {"comms": 2, "personal": 3, "library": 1},
    "board": {"creative": 2, "game": 3, "library": 1, "data": 1},
}
# Platform defaults Kit resolves itself; naming them in a theme file only breaks the other OSes.
PLATFORM_MONO = {"Menlo", "Consolas", "DejaVu Sans Mono"}

# Every `colors` key ThemeConfigColors accepts (gpui-component 0.12 theme/schema.rs).
KIT_KEYS = set("""
accent.background accent.foreground accordion.background background border
button.background button.active.background button.foreground button.hover.background
button.danger.background button.danger.active.background button.danger.foreground button.danger.hover.background
button.info.background button.info.active.background button.info.foreground button.info.hover.background
button.primary.background button.primary.active.background button.primary.foreground button.primary.hover.background
button.secondary.background button.secondary.active.background button.secondary.foreground button.secondary.hover.background
button.success.background button.success.active.background button.success.foreground button.success.hover.background
button.warning.background button.warning.active.background button.warning.foreground button.warning.hover.background
group_box.background group_box.foreground group_box.title.foreground caret
chart.1 chart.2 chart.3 chart.4 chart.5 chart.bullish chart.bearish chart.grid
danger.background danger.active.background danger.foreground danger.hover.background
description_list.label.background description_list.label.foreground drag.border drop_target.background foreground
info.background info.active.background info.foreground info.hover.background input.border
link link.active link.hover
list.background list.active.background list.active.border list.even.background list.head.background
list.hover.background list.highlight.foreground muted.background muted.foreground
popover.background popover.foreground
primary.background primary.active.background primary.foreground primary.hover.background progress.bar.background ring
scrollbar.background scrollbar.thumb.background scrollbar.thumb.hover.background
secondary.background secondary.active.background secondary.foreground secondary.hover.background selection.background
sidebar.background sidebar.accent.background sidebar.accent.foreground sidebar.border sidebar.foreground
sidebar.primary.background sidebar.primary.foreground skeleton.background slider.background slider.thumb.background
success.background success.foreground success.hover.background success.active.background
switch.background switch.thumb.background
tab.background tab.active.background tab.active.foreground tab_bar.background tab_bar.segmented.background tab.foreground
table.background table.active.background table.active.border table.even.background table.head.background
table.head.foreground table.foot.background table.foot.foreground table.hover.background table.row.border
title_bar.background title_bar.border status_bar.background status_bar.border
warning.background warning.active.background warning.hover.background warning.foreground overlay window.border
base.blue base.blue.light base.cyan base.cyan.light base.green base.green.light base.magenta base.magenta.light
base.red base.red.light base.yellow base.yellow.light
""".split())

REQUIRED = ["background", "foreground", "border", "muted.foreground", "primary.background",
            "primary.foreground", "ring", "danger.background", "success.background", "warning.background"]
# Kit's own fallback chain (schema.rs apply_config), so a pair is checked the way Kit renders it.
FALLBACK = {
    "input.border": "border", "popover.background": "background", "popover.foreground": "foreground",
    "group_box.foreground": "foreground", "secondary.foreground": "foreground",
    "accent.background": "secondary.background", "accent.foreground": "foreground",
    "sidebar.foreground": "foreground",
    "sidebar.accent.background": "accent.background", "sidebar.accent.foreground": "accent.foreground",
    "sidebar.primary.background": "primary.background", "sidebar.primary.foreground": "primary.foreground",
    "tab_bar.background": "background", "tab.foreground": "foreground",
    "tab.active.background": "background", "tab.active.foreground": "foreground",
    "list.background": "background", "list.head.background": "list.background",
    "table.head.background": "list.head.background", "table.head.foreground": "muted.foreground",
    "title_bar.background": "background", "status_bar.background": "title_bar.background",
    "link": "primary.background", "switch.background": "secondary.active.background",
    "slider.background": "primary.background", "progress.bar.background": "primary.background",
    "table.active.border": "list.active.border",
    "danger.foreground": "primary.foreground", "success.foreground": "primary.foreground",
    "warning.foreground": "primary.foreground", "info.foreground": "primary.foreground",
}
# Keys Kit fills from its default theme (neutral-200/100 light, neutral-800 dark) when absent.
KIT_DEFAULT = {"light": {"secondary.background": "#E5E5E5", "muted.background": "#F5F5F5"},
               "dark": {"secondary.background": "#262626", "muted.background": "#262626"}}
# Keys Kit blends when absent: (base, tint, tint opacity by mode).
KIT_BLEND = {"group_box.background": ("background", "secondary.background", {"light": 0.4, "dark": 0.3}),
             "sidebar.background": ("background", "border", {"light": 0.15, "dark": 0.15})}
# ThemeConfig's serde field names plus our own allow_violet.
THEME_KEYS = {"is_default", "name", "mode", "font.size", "font.family", "mono_font.family", "mono_font.size",
              "radius", "radius.lg", "window.radius", "shadow", "colors", "highlight", "allow_violet"}
# (text, ground, fail below, warn below, label)
PAIRS = [
    ("foreground", "background", 4.5, 7.0, "body text"),
    ("muted.foreground", "background", 4.5, None, "secondary text"),
    ("muted.foreground", "muted.background", 4.5, None, "secondary text on muted fill"),
    ("muted.foreground", "secondary.background", 4.5, None, "secondary text on secondary fill"),
    ("muted.foreground", "popover.background", 4.5, None, "secondary text in a popover"),
    ("muted.foreground", "group_box.background", 4.5, None, "secondary text in a group box"),
    ("muted.foreground", "list.head.background", 4.5, None, "secondary text in a list header"),
    ("secondary.foreground", "secondary.background", 4.5, None, "secondary button text"),
    ("accent.foreground", "accent.background", 4.5, None, "hovered menu row text"),
    ("primary.foreground", "primary.background", 4.5, None, "primary button text"),
    ("primary.foreground", "primary.hover.background", 4.5, None, "hovered primary button text"),
    ("primary.foreground", "primary.active.background", 4.5, None, "pressed primary button text"),
    ("popover.foreground", "popover.background", 4.5, 7.0, "popover text"),
    ("group_box.foreground", "group_box.background", 4.5, None, "group box text"),
    ("sidebar.foreground", "sidebar.background", 4.5, None, "sidebar text"),
    ("sidebar.accent.foreground", "sidebar.accent.background", 4.5, None, "active sidebar row text"),
    ("sidebar.primary.foreground", "sidebar.primary.background", 4.5, None, "sidebar primary text"),
    ("tab.foreground", "tab_bar.background", 4.5, None, "inactive tab label"),
    ("tab.active.foreground", "tab.active.background", 4.5, None, "active tab label"),
    ("table.head.foreground", "table.head.background", 4.5, None, "table header"),
    ("link", "background", 4.5, None, "link text"),
    ("link", "popover.background", 4.5, None, "link text in a popover"),
    ("danger.background", "background", 4.5, None, "error text"),
    ("danger.background", "popover.background", 4.5, None, "error text in a popover"),
    ("danger.foreground", "danger.background", 4.5, None, "text on danger"),
    ("success.foreground", "success.background", 4.5, None, "text on success"),
    ("warning.foreground", "warning.background", 4.5, None, "text on warning"),
    ("info.foreground", "info.background", 4.5, None, "text on info"),
]
# Non-text marks that carry meaning: (key, ground, fail below, warn below, label), WCAG 1.4.11.
FILLS = [
    ("ring", "background", 3.0, None, "focus ring"),
    ("ring", "popover.background", 3.0, None, "focus ring in a popover"),
    ("ring", "sidebar.background", 3.0, None, "focus ring in the sidebar"),
    ("primary.background", "background", 3.0, None, "primary fill"),
    ("danger.background", "background", 3.0, None, "danger"),
    ("success.background", "background", 3.0, None, "success"),
    ("warning.background", "background", 3.0, None, "warning"),
    ("info.background", "background", 3.0, None, "info"),
    ("input.border", "background", 3.0, None, "input, checkbox and radio outline"),
    ("input.border", "popover.background", 3.0, None, "input, checkbox and radio outline in a popover"),
    ("switch.background", "background", 3.0, None, "off switch track"),
    ("slider.background", "background", 3.0, None, "slider fill"),
    ("progress.bar.background", "background", 3.0, None, "progress value"),
    ("list.active.border", "background", 3.0, None, "selected row border"),
    ("table.active.border", "background", 3.0, None, "selected table row border"),
    ("drag.border", "background", 3.0, None, "drag outline"),
    ("accent.background", "popover.background", 1.15, None, "hovered menu row"),
    ("list.hover.background", "list.background", 1.08, None, "hovered list row"),
    ("secondary.hover.background", "secondary.background", 1.08, None, "hovered secondary button"),
    ("sidebar.accent.background", "sidebar.background", 1.15, None, "active sidebar row"),
] + [(f"chart.{i}", "background", None, 3.0, f"chart series {i}") for i in range(1, 6)]
VIOLET_KEYS = ["primary.background", "ring", "link", "sidebar.primary.background"]


# ---------- colour maths ----------

def parse_hex(h):
    s = str(h).strip()
    if not s.startswith("#"):
        raise ValueError(f"{h!r} is not a hex colour (Kit also takes Tailwind names, but the checker cannot measure them)")
    s = s[1:]
    if len(s) in (3, 4):
        s = "".join(c * 2 for c in s)
    if len(s) not in (6, 8) or not re.fullmatch(r"[0-9a-fA-F]+", s):
        raise ValueError(f"bad hex colour {h!r}")
    r, g, b = (int(s[i:i + 2], 16) / 255 for i in (0, 2, 4))
    a = int(s[6:8], 16) / 255 if len(s) == 8 else 1.0
    return r, g, b, a


def to_hex(r, g, b, a=1.0):
    out = "#%02X%02X%02X" % tuple(round(max(0.0, min(1.0, c)) * 255) for c in (r, g, b))
    return out if a >= 1.0 else out + "%02X" % round(a * 255)


def over(fg, bg):
    r, g, b, a = parse_hex(fg)
    br, bgc, bb, _ = parse_hex(bg)
    return to_hex(r * a + br * (1 - a), g * a + bgc * (1 - a), b * a + bb * (1 - a))


def mix(a, b, t):
    ar, ag, ab, _ = parse_hex(a)
    br, bgc, bb, _ = parse_hex(b)
    return to_hex(ar + (br - ar) * t, ag + (bgc - ag) * t, ab + (bb - ab) * t)


def alpha(h, a):
    r, g, b, _ = parse_hex(h)
    return to_hex(r, g, b, a)


def luminance(h):
    def ch(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b, _ = parse_hex(h)
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def pair(text, ground, base):
    ground = over(ground, base)
    return contrast(over(text, ground), ground)


def is_violet(h):
    r, g, b, _ = parse_hex(h)
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    return 235 <= hue * 360 <= 300 and sat > 0.25 and 0.15 < light < 0.9


def best_on(fill, candidates):
    return max(candidates, key=lambda c: contrast(c, fill))


def reach(colour, toward, grounds, target):
    """Mixes colour toward `toward` in 2 % steps until it reaches target on every ground."""
    for i in range(51):
        m = mix(colour, toward, i / 50)
        if all(contrast(m, g) >= target for g in grounds):
            return m
    return toward


def hls(h):
    r, g, b, _ = parse_hex(h)
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    return hue * 360, light, sat


def hue_gap(a, b):
    d = abs(hls(a)[0] - hls(b)[0]) % 360
    return min(d, 360 - d)


def grey(h):
    return hls(h)[2] < 0.2


def clash(a, b):
    """Two colours a legend cannot tell apart: close in hue and in lightness."""
    return not grey(a) and not grey(b) and hue_gap(a, b) < 30 and contrast(a, b) < 1.5


def tint(ground, ink, target):
    """The ground mixed toward ink in 1 % steps until the step is visible."""
    for i in range(2, 41):
        if contrast(mix(ground, ink, i / 100), ground) >= target:
            break
    return mix(ground, ink, i / 100)


def veil(ink, grounds, target, scale=1.0):
    """Smallest ink alpha whose wash, drawn at `scale` of it, shows on every ground."""
    for i in range(4, 41):
        if all(contrast(over(alpha(ink, i / 100 * scale), g), g) >= target for g in grounds):
            break
    return i / 100


def chart_series(mark, ink, bg, mode, status):
    """Five series led by the accent: hues clear of the status colours, or a grey ramp for a grey accent."""
    if grey(mark):
        top = contrast(ink, bg)
        ramp = [reach(bg, ink, [bg], 3 * (top / 3) ** (k / 4)) for k in range(5)]
        return [ramp[4], ramp[1], ramp[3], ramp[0], ramp[2]]
    sat, tones = (0.50, (0.40, 0.28)) if mode == "light" else (0.55, (0.68, 0.82))
    series, taken = [mark], [mark, *status.values()]
    for offset, light in ((150, tones[0]), (210, tones[1]), (75, tones[0]), (285, tones[1])):
        for turn in range(0, 360, 15):
            hue = (hls(mark)[0] + offset + turn) % 360 / 360
            c = reach(to_hex(*colorsys.hls_to_rgb(hue, light, sat)), ink, [bg], 3.0)
            if not any(clash(c, t) for t in taken):
                break
        series.append(c)
        taken.append(c)
    return series


# ---------- deal ----------

def weighted(rng, weights, avoid=()):
    items = [(k, w) for k, w in weights.items() if w > 0 and k not in avoid]
    if not items:
        items = [(k, w) for k, w in weights.items() if w > 0]
    if not items:
        sys.exit("nothing to deal: every candidate has weight 0 for this kind")
    total = sum(w for _, w in items)
    pick = rng.uniform(0, total)
    for k, w in items:
        pick -= w
        if pick <= 0:
            return k
    return items[-1][0]


def load(name):
    return json.loads((LIB / name).read_text())


def theme_colors(pal, mode, signature, contrast_level="normal"):
    r = pal[mode]
    other = pal["dark" if mode == "light" else "light"]
    bg, surf, raised, ink, muted, border, accent, accent_ink = (r[k] for k in ROLES)
    grounds = [bg, surf, raised]
    high = contrast_level == "high"
    muted = reach(muted, ink, grounds, 7.0 if high else 4.5)
    # Hairlines divide; the stroke is the 3:1 edge of inputs, checkboxes, radios and off switches.
    stroke = reach(border, ink, [bg, raised], 3.0)
    if high:
        border = stroke
    status = dict(STATUS[mode])
    status.update(pal.get("status", {}).get(mode, {}))
    # danger is also error text, so it needs 4.5:1 on the grounds; the others are fills.
    status = {k: reach(v, ink, [bg, raised], 4.5 if k == "danger" else 3.0) for k, v in status.items()}
    inks = [pal["light"]["ink"], pal["dark"]["ink"], "#FFFFFF"]
    link = r.get("accent_text", accent)
    if contrast(link, bg) < 4.5 or contrast(link, raised) < 4.5:
        link = reach(link, ink, [bg, raised], 4.5)
    # An accent too pale to read as a fill becomes a highlighter; marks that need 3:1 take link.
    fill = contrast(accent, bg) >= 3.0 and contrast(accent, raised) >= 3.0
    mark = accent if fill else link
    primary, primary_ink = (accent, accent_ink) if fill else (ink, bg)
    # Hover and pressed move away from the label colour, so the label never loses contrast.
    away = "#000000" if luminance(primary_ink) > luminance(primary) else "#FFFFFF"
    content = raised if pal.get("content") == "raised" else bg
    rail = r.get("rail", surf)
    chart = pal.get("chart", {}).get(mode) or chart_series(mark, ink, bg, mode, status)
    inverted = signature == "inverted-sidebar" and mode == "light"
    # Kit paints accent on every ground (Ghost hover at half alpha in dark), so it is an ink wash.
    wash = max(veil(ink, [raised], 1.2),
               veil(ink, [bg, surf] + ([] if inverted else [rail]), 1.2, 0.5 if mode == "dark" else 1.0))
    # A pale accent (lemon-print) darkens until its 18 % wash shows on the content ground.
    for i in range(21):
        selected = alpha(mix(accent, ink, i / 20), 0.18)
        if contrast(over(selected, content), content) >= 1.2:
            break
    base = {k: reach(v, ink, [bg, raised], 4.5) for k, v in STATUS[mode].items()}
    c = {
        "background": bg, "foreground": ink, "border": border, "input.border": stroke,
        "ring": mark, "caret": ink,
        "muted.background": surf, "muted.foreground": muted,
        "secondary.background": surf, "secondary.foreground": ink,
        "secondary.hover.background": tint(surf, ink, 1.1),
        "secondary.active.background": tint(surf, ink, 1.2),
        "accent.background": alpha(ink, wash), "accent.foreground": ink,
        "primary.background": primary, "primary.foreground": primary_ink,
        "primary.hover.background": mix(primary, away, 0.10),
        "primary.active.background": mix(primary, away, 0.18),
        "link": link, "link.hover": mix(link, ink, 0.2), "link.active": link,
        "selection.background": alpha(accent, 0.30),
        "popover.background": raised, "popover.foreground": ink,
        "group_box.background": raised if content == raised else surf,
        "group_box.foreground": ink, "accordion.background": bg,
        "sidebar.background": rail, "sidebar.foreground": ink, "sidebar.border": border,
        "sidebar.accent.background": tint(rail, ink, 1.2), "sidebar.accent.foreground": ink,
        "sidebar.primary.background": primary, "sidebar.primary.foreground": primary_ink,
        "title_bar.background": bg, "title_bar.border": border,
        "status_bar.background": bg, "status_bar.border": border,
        "tab_bar.background": surf, "tab_bar.segmented.background": surf,
        "tab.background": "#00000000", "tab.foreground": muted,
        "tab.active.background": raised, "tab.active.foreground": ink,
        "list.background": content, "list.even.background": mix(content, ink, 0.02),
        "list.head.background": surf, "list.hover.background": mix(content, ink, 0.06),
        "list.active.background": selected, "list.active.border": mark,
        "list.highlight.foreground": reach(link, ink, [over(selected, content)], 4.5),
        "table.background": content, "table.even.background": mix(content, ink, 0.02),
        "table.head.background": surf, "table.head.foreground": muted,
        "table.hover.background": mix(content, ink, 0.06),
        "table.active.background": selected, "table.active.border": mark,
        "table.row.border": border,
        "description_list.label.background": surf, "description_list.label.foreground": muted,
        "scrollbar.background": "#00000000",
        "scrollbar.thumb.background": mix(bg, ink, 0.25),
        "scrollbar.thumb.hover.background": mix(bg, ink, 0.38),
        "skeleton.background": surf,
        "switch.background": stroke, "switch.thumb.background": raised,
        "slider.background": mark, "slider.thumb.background": raised,
        "progress.bar.background": mark,
        "drag.border": mark, "drop_target.background": alpha(accent, 0.20),
        "overlay": "#0000004D" if mode == "light" else "#00000080",
        "window.border": border,
        "chart.grid": alpha(border, 0.6), "chart.bullish": status["success"], "chart.bearish": status["danger"],
        "base.red": base["danger"], "base.green": base["success"], "base.blue": base["info"],
    }
    c.update({f"base.{k}": v for k, v in BASE[mode].items()})
    c.update({f"chart.{i}": v for i, v in enumerate(chart[:5], 1)})
    for s in ("danger", "success", "warning", "info"):
        c[f"{s}.background"] = status[s]
        c[f"{s}.foreground"] = best_on(status[s], inks)
    if inverted:
        c.update({
            "sidebar.background": other["bg"], "sidebar.foreground": other["ink"],
            "sidebar.border": other["border"],
            "sidebar.accent.background": tint(other["bg"], other["ink"], 1.2),
            "sidebar.accent.foreground": other["ink"],
            "sidebar.primary.background": other["accent"], "sidebar.primary.foreground": other["accent_ink"],
        })
    return c


def build_theme_set(name, kind, pal, typ, deal, contrast_level="normal", system="tasteful"):
    md, lg = RADII[deal["radius"]]
    themes = []
    for mode in ("light", "dark"):
        # Kit's shadow flag only toggles the Button's shadow_xs; cards stay flat either way.
        theme = {"name": f"{name} {mode.capitalize()}", "mode": mode, "radius": md, "radius.lg": lg,
                 "window.radius": lg, "shadow": False, "font.family": typ["ui"]}
        if typ.get("mono"):
            theme["mono_font.family"] = typ["mono"]
        theme["colors"] = theme_colors(pal, mode, deal["signature"], contrast_level)
        themes.append(theme)
    return {
        "$schema": "https://github.com/longbridge/gpui-kit/raw/refs/heads/main/.theme-schema.json",
        "name": name,
        "author": "gpui-taste",
        "_gpui_taste": {
            "system": system, "kind": kind, "deal": deal, "contrast": contrast_level,
            "prefer": pal.get("prefer", "system"),
            "type": {k: typ.get(k) for k in ("ui", "display", "mono", "display_weight", "files")},
            "density": DENSITY[deal["density"]],
            "notes": {"palette": pal["note"], "type": typ["note"]},
        },
        "themes": themes,
    }


def vetoes(deal, pal):
    """Reasons library/compat.json rejects this hand; every listed dial of a rule must match."""
    facts = dict(deal, skeleton=pal.get("skeleton"))
    return [rule["why"] for rule in load("compat.json")
            if all(facts.get(dial) in values for dial, values in rule["when"].items())]


def off_kind(pinned, kind, pals, types):
    """Pinned dials whose value the kind gives no weight; the system face is the documented fallback."""
    weights = {
        "palette": {i: p["kinds"].get(kind, 0) for i, p in pals.items()},
        "type": {i: t["kinds"].get(kind, 0) for i, t in types.items()},
        "radius": RADIUS_BY_KIND[kind],
        "density": DENSITY_BY_KIND[kind],
        "signature": {s: w.get(kind, 0) for s, w in SIGNATURES.items()},
        "layout": {l: w.get(kind, 0) for l, w in LAYOUTS.items()},
    }
    return [(d, v) for d, v in pinned.items() if not weights[d].get(v, 0) and v != "system"]


def cmd_deal(args):
    seed = args.seed if args.seed is not None else random.SystemRandom().randrange(2 ** 31)
    rng = random.Random(seed)
    hist_path = Path(args.history) if args.history else None
    history = json.loads(hist_path.read_text()) if hist_path and hist_path.exists() else []
    recent = history[-3:]
    pals = {p["id"]: p for p in load("palettes.json")}
    types = {t["id"]: t for t in load("type.json")}
    last_skeleton = pals.get(history[-1]["palette"], {}).get("skeleton") if history else None
    pinned = {d: getattr(args, d) for d in DIALS if getattr(args, d)}
    rebuild = len(pinned) == len(DIALS)
    kind = args.kind
    reasons = []
    for attempt in range(1 if rebuild else 240):
        # History is a preference: when it leaves only vetoed hands, the veto wins.
        fresh = attempt < 60

        def avoid(key):
            return {h.get(key) for h in recent} if fresh else set()

        stale = avoid("palette") | {i for i, p in pals.items() if fresh and p.get("skeleton") == last_skeleton}
        deal = {
            "palette": weighted(rng, {i: p["kinds"].get(kind, 0) for i, p in pals.items()}, stale),
            "type": weighted(rng, {i: t["kinds"].get(kind, 0) for i, t in types.items()}, avoid("type")),
            "radius": weighted(rng, RADIUS_BY_KIND[kind]),
            "density": weighted(rng, DENSITY_BY_KIND[kind]),
            "signature": weighted(rng, {s: w.get(kind, 0) for s, w in SIGNATURES.items()}, avoid("signature")),
            "layout": weighted(rng, {l: w.get(kind, 0) for l, w in LAYOUTS.items()}, avoid("layout")),
        }
        deal.update(pinned)
        pal, typ = pals[deal["palette"]], types[deal["type"]]
        name = args.name or pal["id"].replace("-", " ").title()
        ts = build_theme_set(name, kind, pal, typ, deal, args.contrast)
        why = vetoes(deal, pal) + check_theme_set(ts, "tasteful")[0]
        if not why:
            break
        reasons += [w for w in why if w not in reasons]
    err = sys.stderr
    if why:
        for w in why if rebuild else reasons:
            print(f"FAIL {w}", file=err)
        sys.exit("DEAL: FAIL (no hand passes with "
                 + (" ".join(f"--{d} {v}" for d, v in pinned.items()) or "this kind")
                 + "; nothing written. Drop the pin a reason names.)")
    for w in reasons:
        print(f"redealt: {w}", file=err)
    if not fresh:
        print("redealt: the history left only vetoed hands, so this deal may repeat a recent dial", file=err)
    for d, v in off_kind(pinned, kind, pals, types):
        print(f"WARN --{d} {v} has no weight for kind {kind}: an off-kind pin is a choice, not a deal; "
              "say why in DESIGN.md", file=err)
    if 2 < len(pinned) < len(DIALS):
        print(f"WARN {len(pinned)} dials pinned ({', '.join(pinned)}): this is a choice, not a deal; "
              "say why in DESIGN.md", file=err)
    out = json.dumps(ts, indent=2) + "\n"
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(out)
    else:
        sys.stdout.write(out)
    # A fully pinned hand is a rebuild of an earlier deal, so it never enters the history.
    if hist_path and not rebuild:
        hist_path.parent.mkdir(parents=True, exist_ok=True)
        history.append(deal)
        hist_path.write_text(json.dumps(history, indent=1) + "\n")
    print(("rebuilt: " if rebuild else "dealt: ") + " ".join(f"{d}={deal[d]}" for d in DIALS)
          + ("" if rebuild else f" (seed {seed})"), file=err)
    print(f"themes: {ts['themes'][0]['name']!r}, {ts['themes'][1]['name']!r}", file=err)
    print(f"palette: {pal['note']}", file=err)
    print(f"type: {typ['note']}", file=err)
    print(f"density: {DENSITY[deal['density']]['note']}", file=err)
    if pal.get("prefer") == "dark":
        print("mode: dark-first palette; set START_MODE to Some(ThemeMode::Dark) in load_theme.rs", file=err)
    if typ["id"] != "system":
        print(f"fonts: {typ['files']} Bundled with the skill; copy them into the app with: design.py fonts "
              + (f"--theme {args.out}" if args.out else f"--type {typ['id']}") + " --out assets/fonts", file=err)
        print(f"type consts: UI={typ['ui']!r} DISPLAY={typ['display']!r} "
              f"DISPLAY_WEIGHT={typ['display_weight']} MONO={typ.get('mono')!r}", file=err)
    print(f"rebuild: design.py deal --kind {kind} --name {name!r} "
          + " ".join(f"--{d} {deal[d]}" for d in DIALS)
          + (" --contrast high" if args.contrast == "high" else ""), file=err)


def cmd_strata(args):
    """Builds the Simple system's ThemeSet from systems/simple/palette.json and one of its tints."""
    pal = json.loads((SKILL / "systems" / "simple" / "palette.json").read_text())
    tint = pal["tints"][args.accent]
    for mode in ("light", "dark"):
        pal[mode].update(tint[mode])
    typ = {"id": "system", "ui": ".SystemUIFont", "display": ".SystemUIFont", "mono": None,
           "display_weight": 600, "files": "None.", "note": "System face on every platform."}
    deal = {"palette": f"strata-{args.accent}", "type": "system", "radius": "soft", "density": "regular",
            "signature": "none", "layout": "any"}
    ts = build_theme_set(args.name, "any", pal, typ, deal, args.contrast, system="simple")
    out = json.dumps(ts, indent=2) + "\n"
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(out)
    else:
        sys.stdout.write(out)


# ---------- check ----------

def check_theme(theme, system):
    fails, warns = [], []
    name = theme.get("name") or "<unnamed>"
    mode = theme.get("mode", "light")
    label = f"{name}"
    if not isinstance(theme.get("colors"), dict):
        return [f"{label}: colors must be an object of Kit colour keys"], warns
    colors = dict(theme["colors"])
    if "mode" not in theme:
        warns.append(f"{label}: no mode key; Kit reads that as light")
    if mode not in ("light", "dark"):
        fails.append(f"{label}: mode must be light or dark, got {mode!r}")
        return fails, warns
    for key in sorted(set(theme) - THEME_KEYS):
        fails.append(f"{label}: unknown theme key {key!r} (check ThemeConfig in theme/schema.rs); Kit ignores it")
    for key in sorted(set(colors) - KIT_KEYS):
        fails.append(f"{label}: unknown colors key {key!r} (check theme/schema.rs); Kit ignores it")
    for key, value in list(colors.items()):
        try:
            parse_hex(value)
        except ValueError as e:
            fails.append(f"{label}: {key}: {e}")
            del colors[key]
    missing = [k for k in REQUIRED if k not in colors]
    if missing:
        fails.append(f"{label}: missing required keys: {', '.join(missing)}")
        return fails, warns

    def resolve(key):
        seen = set()
        while key and key not in colors and key not in seen:
            seen.add(key)
            if key in KIT_BLEND:
                base_key, tint, t = KIT_BLEND[key]
                return mix(resolve(base_key), resolve(tint), t[mode])
            if key in KIT_DEFAULT[mode]:
                return KIT_DEFAULT[mode][key]
            key = FALLBACK.get(key)
        return colors.get(key)

    base = colors["background"]
    for text, ground, lo, warn_lo, what in PAIRS:
        t, g = resolve(text), resolve(ground)
        if t is None or g is None:
            continue
        ratio = pair(t, g, base)
        if ratio < lo:
            fails.append(f"{label}: {what}: {text} on {ground} is {ratio:.2f}:1, needs {lo}:1")
        elif warn_lo and ratio < warn_lo:
            warns.append(f"{label}: {what}: {text} on {ground} is {ratio:.2f}:1, aim for {warn_lo}:1")
    # One muted cannot serve a light window and a dark rail; an inverted rail holds SidebarMenu only.
    inverted = pair(resolve("sidebar.background"), base, base) >= 3.0
    if not inverted:
        ratio = pair(colors["muted.foreground"], resolve("sidebar.background"), base)
        if ratio < 4.5:
            fails.append(f"{label}: secondary text in the sidebar: muted.foreground on sidebar.background "
                         f"is {ratio:.2f}:1, needs 4.5:1")
    for key, ground, lo, warn_lo, what in FILLS:
        value, g = resolve(key), resolve(ground)
        if value is None or g is None:
            continue
        ratio = pair(value, g, base)
        if lo and ratio < lo:
            fails.append(f"{label}: {what}: {key} is {ratio:.2f}:1 against {ground}, needs {lo}:1 to be seen")
        elif warn_lo and ratio < warn_lo:
            warns.append(f"{label}: {what}: {key} is {ratio:.2f}:1 against {ground}, aim for {warn_lo}:1")
    # Kit's Ghost hover and pressed Toggle paint accent on the ground they sit on, at half alpha in dark.
    ghost = resolve("accent.background")
    if ghost:
        r, g, b, a = parse_hex(ghost)
        ghost = to_hex(r, g, b, a * (0.5 if mode == "dark" else 1.0))
        for ground in ["background", "secondary.background"] + ([] if inverted else ["sidebar.background"]):
            ratio = pair(ghost, resolve(ground), base)
            if ratio < 1.15:
                fails.append(f"{label}: hovered ghost button: accent.background is {ratio:.2f}:1 against "
                             f"{ground}, needs 1.15:1 to be seen")
    highlight = resolve("list.highlight.foreground")
    for key, rows in (("list.active.background", "list.background"), ("table.active.background", "table.background")):
        active = resolve(key)
        if not active:
            continue
        # Kit clamps the active fills to 20 % alpha, and ListItem draws that fill as the only cue.
        r, g, b, a = parse_hex(active)
        rest = over(resolve(rows) or base, base)
        ground = over(to_hex(r, g, b, min(a, 0.2)), rest)
        if contrast(ground, rest) < 1.15:
            fails.append(f"{label}: selected row: {key} is {contrast(ground, rest):.2f}:1 against {rows}, "
                         "needs 1.15:1 to be seen")
        ratio = contrast(over(highlight, ground), ground) if highlight and key.startswith("list") else 4.5
        if ratio < 4.5:
            fails.append(f"{label}: match text on a selected row: list.highlight.foreground is {ratio:.2f}:1, needs 4.5:1")
    series = [resolve(f"chart.{i}") for i in range(1, 6)]
    for i, a in enumerate(series):
        for j, b in enumerate(series[:i]):
            if a and b and contrast(a, b) < 1.2 and (grey(a) or grey(b) or hue_gap(a, b) < 15):
                fails.append(f"{label}: chart.{j + 1} {b} and chart.{i + 1} {a} read as one series")
        for s in ("danger", "warning", "success", "info"):
            if a and i and clash(a, resolve(f"{s}.background")):
                warns.append(f"{label}: chart.{i + 1} {a} reads as the {s} colour")
    if pair(colors["border"], base, base) < 1.1:
        warns.append(f"{label}: border barely differs from background ({pair(colors['border'], base, base):.2f}:1)")
    if theme.get("shadow") is True:
        warns.append(f"{label}: shadow is true: it only adds the Button's shadow_xs; both systems keep it off")
    if theme.get("mono_font.family") in PLATFORM_MONO:
        warns.append(f"{label}: mono_font.family {theme['mono_font.family']!r} exists on one OS only; leave it "
                     "unset and Kit picks the platform mono")
    if theme.get("font.size") not in (None, 16):
        warns.append(f"{label}: font.size {theme['font.size']} moves the rem root; keep 16 and let zoom change it")
    hue, light, sat = hls(over(colors["primary.background"], base))
    if system != "simple" and mode == "light" and 212 <= hue < 235 and sat >= 0.7 and 0.5 <= light <= 0.7:
        warns.append(f"{label}: primary.background {colors['primary.background']} is the stock bright blue "
                     "of generated UI; keep it only as a brand colour")
    if system != "simple" and not theme.get("allow_violet"):
        for key in VIOLET_KEYS:
            value = resolve(key)
            if value and is_violet(over(value, base)):
                fails.append(f"{label}: {key} {value} is violet, the stock generated-UI accent: deal again, "
                             "or set \"allow_violet\": true on the theme with the brand reason in DESIGN.md")
    radius, radius_lg = theme.get("radius"), theme.get("radius.lg")
    for k, v in (("radius", radius), ("radius.lg", radius_lg)):
        if v is not None and (not isinstance(v, int) or isinstance(v, bool) or v < 0):
            fails.append(f"{label}: {k} must be a non-negative integer (Kit parses usize)")
    if isinstance(radius, int) and isinstance(radius_lg, int) and radius > radius_lg:
        fails.append(f"{label}: radius ({radius}) must not exceed radius.lg ({radius_lg})")
    if isinstance(radius, int) and radius > 16:
        warns.append(f"{label}: radius {radius} rounds controls into pills; Kit's xl tier is already radius*2")
    size = theme.get("font.size")
    if size is not None and (isinstance(size, bool) or not isinstance(size, (int, float)) or size <= 0):
        fails.append(f"{label}: font.size must be a positive number (Kit parses f32), got {size!r}")
    return fails, warns


def check_theme_set(ts, system):
    fails, warns = [], []
    if not ts.get("name"):
        fails.append("theme set has no name")
    themes = ts.get("themes") or []
    if not themes:
        return fails + ["theme set has no themes"], warns
    names = [t.get("name") for t in themes]
    if len(set(names)) != len(names):
        fails.append(f"duplicate theme names: {names}")
    modes = {t.get("mode", "light") for t in themes}
    if modes != {"light", "dark"}:
        fails.append("a theme set needs one light and one dark theme: load_theme.rs looks both up by name")
    for theme in themes:
        if not isinstance(theme, dict):
            return fails + ["every entry of themes must be an object"], warns
        f, w = check_theme(theme, system)
        fails += f
        warns += w
    return fails, warns


def report(fails, warns, tag):
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    print(f"{tag}:", "FAIL" if fails else "PASS")
    sys.exit(1 if fails else 0)


def font_families(folder):
    """Family names (name ids 1 and 16) of every .ttf and .otf under folder."""
    names = set()
    for f in Path(folder).rglob("*"):
        if f.suffix.lower() not in (".ttf", ".otf"):
            continue
        data = f.read_bytes()
        try:
            for i in range(struct.unpack(">H", data[4:6])[0]):
                tag, _, at, _ = struct.unpack(">4sIII", data[12 + 16 * i:28 + 16 * i])
                if tag != b"name":
                    continue
                count, strings = struct.unpack(">HH", data[at + 2:at + 6])
                for j in range(count):
                    platform, _, _, name_id, size, start = struct.unpack(">6H", data[at + 6 + 12 * j:at + 18 + 12 * j])
                    if name_id in (1, 16):
                        raw = data[at + strings + start:at + strings + start + size]
                        names.add(raw.decode("latin-1" if platform == 1 else "utf-16-be", "replace"))
        except struct.error:
            pass
    return names


def bundled():
    """family -> (folder, {weight: file}) from fonts/*/source.json, less the files GPUI cannot reach by weight."""
    out = {}
    for source in sorted(FONTS.glob("*/source.json")):
        data = json.loads(source.read_text())
        out[data["family"]] = (source.parent, {f["weight"]: f["file"] for f in data["files"] if "gpui_weight" not in f})
    return out


def font_needs(typ):
    """family -> the weights a pairing asks of it: the ramp for UI, the display weight, 400 for mono."""
    needs = {}
    for family, weights in ((typ["ui"], typ.get("ui_weights", RAMP)), (typ["display"], [typ["display_weight"]]),
                            (typ.get("mono"), [400])):
        if family and not family.startswith("."):
            needs.setdefault(family, set()).update(weights)
    return needs


def named_families(ts):
    named = {t.get(k) for t in ts.get("themes") or [] if isinstance(t, dict) for k in ("font.family", "mono_font.family")}
    named.add(((ts.get("_gpui_taste") or {}).get("type") or {}).get("display"))
    return sorted(n for n in named if isinstance(n, str) and not n.startswith("."))


def check_fonts(ts, fonts, src, theme="themes/theme.json"):
    """GPUI only logs a missing family and draws the fallback face, so the files are checked here."""
    fails, warns = [], []
    named = named_families(ts)
    if not named:
        return fails, warns
    ours = bundled()
    copy = f"design.py fonts --theme {theme} --out {fonts or 'assets/fonts'}"
    if not fonts:
        # With no app folder to read, the names are still held to the skill's own bundle.
        strangers = [n for n in named if n not in ours]
        if strangers:
            warns.append(f"fonts not verified: {', '.join(strangers)} is not in the skill's bundle; GPUI falls back "
                         "silently when a family is missing. Run check with --fonts <dir of .ttf/.otf> --src <dir>")
        else:
            warns.append(f"the app's fonts were not checked: {', '.join(named)} match the skill's bundle; copy them "
                         f"with `{copy}`, then run check with --fonts assets/fonts --src <dir>")
        return fails, warns
    found = font_families(fonts)
    # The ThemeSet only records these weights; the rest of a family's files stay a WARN.
    typ = (ts.get("_gpui_taste") or {}).get("type") or {}
    need = {typ.get("display"): {typ.get("display_weight")}}
    for t in ts.get("themes") or []:
        for k in ("font.family", "mono_font.family"):
            need.setdefault(t.get(k), set()).add(400)
    for n in named:
        if n not in found:
            fails.append(f"font family {n!r} is in no file under {fonts} (families found: "
                         f"{', '.join(sorted(found)) or 'none'}): "
                         + (f"copy it with `{copy}`" if n in ours else "bundle it, fix the name, or run the rebuild "
                            "line with --type set to a pairing the skill bundles"))
        elif n in ours:
            here = {f.name for f in Path(fonts).rglob("*") if f.is_file()}
            for must, out in ((True, fails), (False, warns)):
                gone = [f"{w} ({file})" for w, file in sorted(ours[n][1].items())
                        if file not in here and (w in need.get(n, ())) == must]
                if gone:
                    out.append(f"{n}: no file for weight {', '.join(gone)} under {fonts}; GPUI draws the nearest "
                               f"weight it has. Copy the family with `{copy}`")
    if src and not any("add_fonts(" in f.read_text(errors="replace") for f in Path(src).rglob("*.rs")):
        fails.append(f"no add_fonts( call under {src}: the bundled fonts are never registered")
    elif not src:
        warns.append("font registration not verified: pass --src <dir> to look for the add_fonts( call")
    return fails, warns


def copy_fonts(families, out):
    """Copies each family's reachable files and its OFL.txt to out/<slug>/; returns the font paths written."""
    ours, written = bundled(), []
    for family in families:
        folder, files = ours[family]
        dest = Path(out) / folder.name
        dest.mkdir(parents=True, exist_ok=True)
        # The OFL asks that the licence travels with every copy.
        shutil.copy2(folder / "OFL.txt", dest / "OFL.txt")
        for _, file in sorted(files.items()):
            shutil.copy2(folder / file, dest / file)
            written.append(dest / file)
    return written


def cmd_fonts(args):
    if args.theme:
        families = named_families(json.loads(Path(args.theme).read_text()))
    else:
        families = sorted(font_needs({t["id"]: t for t in load("type.json")}[args.type]))
    if not families:
        print("FONTS: PASS (the system face: nothing to copy or register)")
        return
    strangers = [f for f in families if f not in bundled()]
    if strangers:
        report([f"{f!r} is not bundled with the skill (bundled: {', '.join(bundled())})" for f in strangers], [], "FONTS")
    written = copy_fonts(families, args.out)
    size = sum(f.stat().st_size for f in written)
    print(f"copied {len(written)} files, {size // 1024} KB, and each family's OFL.txt to {args.out}: {', '.join(families)}",
          file=sys.stderr)
    print(f"register them before the first window; the paths are relative to a .rs file in {args.rs_dir}/ "
          "(--rs-dir names another folder):", file=sys.stderr)
    print("cx.text_system()\n    .add_fonts(vec![")
    for f in written:
        print(f'        Cow::Borrowed(include_bytes!("{Path(os.path.relpath(f, args.rs_dir)).as_posix()}")),')
    print('    ])\n    .expect("bundled fonts load");')
    print("FONTS: PASS")


def cmd_check(args):
    ts = json.loads(Path(args.theme).read_text())
    if not isinstance(ts, dict):
        report(["a ThemeSet is a JSON object"], [], "CHECK")
    system = args.system or (ts.get("_gpui_taste") or {}).get("system", "tasteful")
    fails, warns = check_theme_set(ts, system)
    f, w = check_fonts(ts, args.fonts, args.src, args.theme)
    report(fails + f, warns + w, "CHECK")


def cmd_check_library(_args):
    fails, warns = [], []
    typ = load("type.json")[0]
    pals = load("palettes.json")
    for rule in load("compat.json"):
        known = {"palette": {p["id"] for p in pals}, "type": {t["id"] for t in load("type.json")},
                 "radius": set(RADII), "density": set(DENSITY), "signature": set(SIGNATURES),
                 "layout": set(LAYOUTS), "skeleton": {p.get("skeleton") for p in pals}}
        for dial, values in rule["when"].items():
            for v in set(values) - known.get(dial, set()):
                fails.append(f"compat.json: unknown {dial} {v!r}")
    vetoed = 0
    for pal in pals:
        missing = [r for m in ("light", "dark") for r in ROLES if r not in pal.get(m, {})]
        if missing or not pal.get("skeleton"):
            fails.append(f"{pal['id']}: missing roles {missing} or skeleton")
            continue
        tinted = pal["skeleton"] in ("tinted-paper", "deep-paper", "coloured-ground", "ink-ruled")
        if tinted and contrast(pal["light"]["bg"], "#FFFFFF") < 1.15:
            fails.append(f"{pal['id']}: a {pal['skeleton']} light ground must sit 1.15:1 or more from white, "
                         f"or it is airy-light ({contrast(pal['light']['bg'], '#FFFFFF'):.2f}:1)")
        for mode in ("light", "dark"):
            accent, danger = pal[mode]["accent"], dict(STATUS[mode], **pal.get("status", {}).get(mode, {}))["danger"]
            # A neutral danger (ink) is the declared way out for a brand that is red.
            if hls(danger)[2] > 0.15 and hls(accent)[2] > 0.15 and hue_gap(accent, danger) < 30 \
                    and contrast(accent, danger) < 1.5:
                fails.append(f"{pal['id']} {mode}: accent {accent} and danger {danger} read as one colour; "
                             "override status.danger (another hue, or the ink)")
        for sig in ("ink-rule", "inverted-sidebar"):
            deal = {"palette": pal["id"], "type": typ["id"], "radius": "soft", "density": "regular",
                    "signature": sig, "layout": "rail-list-detail"}
            for level in ("normal", "high"):
                f, w = check_theme_set(build_theme_set(pal["id"], "editor", pal, typ, deal, level), "tasteful")
                if sig == "inverted-sidebar":
                    # Only this signature rewrites colours; a failing rail is a veto the dealer redraws.
                    vetoed += bool(f) and level == "normal"
                    continue
                fails += [f"[{level}] {x}" for x in f]
                warns += [f"[{level}] {x}" for x in w]
    ours = bundled()
    for source in sorted(FONTS.glob("*/source.json")):
        if not (source.parent / "OFL.txt").is_file():
            fails.append(f"fonts/{source.parent.name}: no OFL.txt beside the files")
        for f in json.loads(source.read_text())["files"]:
            # source.json holds upstream's digest, so a match is what "unmodified" means in NOTICE.
            if hashlib.sha256((source.parent / f["file"]).read_bytes()).hexdigest() != f["sha256"]:
                fails.append(f"fonts/{source.parent.name}/{f['file']}: differs from the upstream file in source.json")
    on_disk = font_families(FONTS)
    for t in load("type.json"):
        for family, weights in font_needs(t).items():
            if family not in ours or family not in on_disk:
                fails.append(f"type.json {t['id']}: family {family!r} is in no bundled font file")
                continue
            for w in sorted(weights - set(ours[family][1])):
                fails.append(f"type.json {t['id']}: {family} has no file GPUI draws at weight {w} "
                             f"(bundled: {sorted(ours[family][1])})")
    print(f"NOTE {len(ours)} font families bundled, {sum(len(f) for _, f in ours.values())} files GPUI reaches by weight")
    print(f"NOTE inverted-sidebar is vetoed for {vetoed} of {len(pals)} palettes (the rail fails a pair)")
    report(fails, warns, "LIBRARY")


# ---------- lint ----------

# Emoji, dingbats and U+26xx pictographs fail, with or without the emoji selector U+FE0F.
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-⛿✀-➿⬀-⯿⌚⌛⏩-⏳⏸-⏺\uFE0F]")
# Suits, notes, chess, dice and accidentals are content, not pictures.
DATA_GLYPHS = re.compile("[♔-♯⚀-⚅]")
# Arrows, geometric shapes, vertical and midline ellipses, the info sign: text standing in for an icon.
GLYPH = re.compile("[←-⇿■-◿⋮⋯ℹ]")
KEY_LABEL = re.compile(r"(?:(?:Ctrl|Cmd|Alt|Shift|Opt|Option|Super|Win|Fn|Tab|Enter|Esc|Space|F\d+|[A-Z0-9]|"
                       r"[⌘⌥⌃⇧⇥⇤↵↩⇪⌫⌦⎋←↑→↓])[+\- ]?)+")
KEY_LINE = re.compile(r"Kbd|[Kk]eystroke|[Ss]hortcut|[Kk]ey_?[Bb]inding")
SLOP = re.compile(r"\b(welcome back|supercharge\w*|seamless(ly)?|effortless(ly)?|revolutionary|"
                  r"next-gen|cutting-edge|empower\w*|elevate your (workflow|experience|productivity|business|team|game)|"
                  r"lorem ipsum|magic(al|ally)\b|ai-powered|smart\s+\w+\s+for\s+everyone|"
                  r"oops|something went wrong(?![^\"]*[:{])|unlock the (full )?(power|potential)|unleash\w*|"
                  r"get started in (seconds|minutes)|in just a few clicks)", re.I)
PLACEHOLDER = re.compile(r"\b(TODO|FIXME|XXX):|^(placeholder( text)?|lorem)$|\blorem ipsum\b", re.I)
TW_HUES = (r"red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|"
           r"fuchsia|pink|rose|slate|gray|zinc|neutral|stone")
HARD_COLOUR = re.compile(r"\b(rgb|rgba|hsla|hsl|oklch)\(|gpui(_kit)?::(red|green|blue|yellow|black|white)\(\)|"
                         r"(?<![\w.])(red|green|blue|yellow|black|white)\(\)|\b(Hsla|Rgba)\s*\{|\bopaque_grey\(|"
                         r"\b(" + TW_HUES + r")_\d{2,3}\(|try_parse_color\(\s*\"(" + TW_HUES + r")-\d")
# Six or eight digits, or any hex inside a colour parser: "#beef" as a channel name is not a colour.
HEX_LIT = re.compile(r'"#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})"|Hsla::parse_hex\(|try_parse_color\("#')
TW_TEXT = re.compile(r"\.text_(xs|sm|base|lg|xl|2xl|3xl|4xl|5xl|6xl)\(\)")
REM_TEXT = re.compile(r"\.text_size\(\s*rems\(\s*([0-9.]+)")
TW_RADIUS = re.compile(r"\.rounded(_(none|xs|sm|md|lg|xl|2xl|3xl|full))?\(\)")
STOCK_RADIUS = re.compile(r"\.rounded_((t|b|l|r|tl|tr|bl|br)_)?(xs|sm|md|lg|xl|2xl|3xl)\(")
PX_RADIUS = re.compile(r"\.rounded\(\s*px\(\s*([0-9.]+)")
SHADOW = re.compile(r"\.shadow_(2xs|xs|sm|md|lg|xl|2xl)\(\)")
BLUR_SHADOW = re.compile(r"box_shadow\(\s*[^,]+,[^,]+,\s*px\(\s*([0-9.]+)")
EDGE_BAR = re.compile(r"\.border_[lr]_(2|3|4|8)\(")
STR_LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')
# Element ids are never shown: .id("x"), <Kit type>::new("x", ElementId::Name("x"), a bare ("x", n) tuple.
ID_TYPES = ("Button|Checkbox|Switch|Radio|Slider|Tab|Tabs|TabBar|Popover|Dropdown|DropdownMenu|Input|Select|"
            "Dialog|Sheet|Link|Sidebar|Accordion|ListItem|Alert|Toggle|ToggleGroup|Combobox|DatePicker|"
            "ColorPicker|Rating|Pagination|Stepper|Icon")
ID_LIT = re.compile(r'((\.id\(\(?|\b(' + ID_TYPES + r')::new\(|ElementId::\w+\()\s*"(?:[^"\\]|\\.)*"'
                    r'|(?<![\w!])\(\s*"(?:[^"\\]|\\.)*"(?=\s*,\s*[\w.]+\s*\)))')
# Strings on these lines are for developers or logs, never for the window.
NOT_UI = re.compile(r"\b(log|tracing)::\w+!|\b(e?println|e?print|panic|unreachable|unimplemented|todo|bail|anyhow|"
                    r"debug|info|warn|error|trace|(debug_)?assert\w*)!\s*\(|\.expect\(|\.context\(|unwrap_or_else|"
                    r"debug_selector|include_(str|bytes)!|#\[")
PX_TEXT = re.compile(r"\.(text_size|font_size)\(\s*px\(")
ALLOW = re.compile(r"//\s*taste:\s*allow\s+([\w\-, ]+)")
BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.S)
TAG_VARIANT = re.compile(r"\bTag::(primary|secondary|danger|success|warning|info|color|custom)\(")


def is_theme_file(path, text):
    return path.stem in ("theme", "tokens") or "gpui-taste: tokens" in "\n".join(text.splitlines()[:5])


def lint_text(path, text):
    out = []
    theme = is_theme_file(path, text)
    radii, tags = set(), set()
    in_test, depth, allowed_next = False, 0, set()
    primaries, fn_line, tinted, muted_text = 0, 0, 0, 0
    # Block comments become spaces so line numbers hold.
    text = BLOCK_COMMENT.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    for n, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        allowed, allowed_next = set(allowed_next), set()
        m = ALLOW.search(line)
        if m:
            rules = {r.strip() for r in m.group(1).split(",")}
            allowed |= rules
            if s.startswith("//"):
                allowed_next = rules
        if s.startswith(("#[cfg(test)]", "#[gpui::test", "#[gpui_kit::test")):
            in_test = True
        if in_test:
            # Plain brace count: a brace inside a test's string literal miscounts.
            depth += line.count("{") - line.count("}")
            if depth <= 0 and ("}" in line or s.endswith(";")):
                in_test, depth = False, 0
            continue
        if s.startswith("//"):
            continue
        # A // inside a string (a URL) is not a comment.
        line = re.sub(r'("(?:[^"\\]|\\.)*")|//.*$', lambda m: m.group(1) or "", line)

        def hit(level, rule, msg):
            if rule not in allowed:
                out.append((level, f"{path}:{n}", rule, msg))

        if re.search(r"\bfn\s+\w+", line):
            if primaries > 1:
                out.append(("WARN", f"{path}:{fn_line}", "many-primaries",
                            f"{primaries} primary buttons in one fn: one per decision area"))
            primaries, fn_line = 0, n
        primaries += line.count(".primary()")
        tags.update(TAG_VARIANT.findall(line))
        tinted += line.count(".text_color(")
        muted_text += len(re.findall(r"\.text_color\([^)]*muted_foreground", line))
        for lit in ([] if NOT_UI.search(line) else STR_LIT.findall(ID_LIT.sub(r"\2", line))):
            if EMOJI.search(DATA_GLYPHS.sub("", lit)):
                hit("FAIL", "emoji-as-icon", f"emoji or dingbat in UI text {lit!r}: use Icon/IconName from the one icon set")
            elif GLYPH.search(lit) and not (KEY_LINE.search(line) or KEY_LABEL.fullmatch(lit)):
                hit("FAIL", "glyph-as-icon", f"arrow or shape glyph in UI text {lit!r}: use Icon/IconName, or words")
            elif DATA_GLYPHS.search(lit):
                hit("WARN", "glyph-symbol", f"symbol glyph in {lit!r}: fine as data (a suit, a note), never as an icon")
            if SLOP.search(lit):
                hit("FAIL", "slop-copy", f"generated-UI copy {lit!r}: say what the thing does, plainly")
            if PLACEHOLDER.search(lit):
                hit("FAIL", "placeholder-copy", f"placeholder text shipped in UI {lit!r}")
            if lit.endswith("!") and len(lit) > 3 and " " in lit:
                hit("WARN", "exclaim", f"exclamation in UI copy {lit!r}")
            if "..." in lit:
                hit("WARN", "ellipsis", f"three periods in {lit!r}: use the ellipsis character …")
        if theme:
            continue
        if HARD_COLOUR.search(line):
            hit("FAIL", "raw-colour", "colour literal outside the theme: read a role from cx.theme()")
        if HEX_LIT.search(line):
            hit("FAIL", "raw-hex", "hex colour outside the theme: put it in theme.json and read the role")
        if STOCK_RADIUS.search(line):
            hit("FAIL", "stock-radius", "stock radius tier: use cx.theme().radius / radius_lg")
        if PX_TEXT.search(line):
            hit("WARN", "raw-type-size", "px font size: use the text_xs() to text_xl() ramp so font.size scales it")
        big = REM_TEXT.search(line)
        if (TW_TEXT.search(line) and not re.search(r"text_(xs|sm|base|lg|xl)\(\)", line)) or (big and float(big.group(1)) > 1.25):
            hit("WARN", "display-type", "text above xl: one display line per view (a title or a key figure)")
        blur = BLUR_SHADOW.search(line)
        if SHADOW.search(line) or (blur and float(blur.group(1)) > 0):
            hit("WARN", "raw-shadow", "blurred shadow: Kit's popover_style/dialog own elevation; cards stay flat")
        if "linear_gradient(" in line or "linear-gradient(" in line:
            hit("WARN", "gradient", "gradient: keep only with a stated brand reason in DESIGN.md")
        if "WindowBackgroundAppearance::" in line and "Opaque" not in line:
            hit("WARN", "blur", "translucent window: text contrast then depends on the wallpaper; state the reason")
        if EDGE_BAR.search(line):
            hit("WARN", "edge-bar", "thick one-edge border: a selection marker is a fill and a full border, never a side bar")
        if ".rounded_full()" in line:
            hit("WARN", "rounded-full", "use rounded_full_style(cx) so a square theme squares this too")
        if ".cursor_pointer()" in line:
            hit("WARN", "pointer-cursor", "pointing hand is for links; Kit controls keep the arrow cursor")
        for m in TW_RADIUS.finditer(line):
            radii.add(m.group(0))
        for m in PX_RADIUS.finditer(line):
            radii.add(f"px({m.group(1)})")
    if primaries > 1:
        out.append(("WARN", f"{path}:{fn_line}", "many-primaries",
                    f"{primaries} primary buttons in one fn: one per decision area"))
    if len(radii) > 2:
        out.append(("WARN", str(path), "radius-drift",
                    f"{len(radii)} hard-coded radii ({', '.join(sorted(radii))}): use cx.theme().radius / radius_lg"))
    if len(tags) > 4:
        out.append(("WARN", str(path), "rainbow-tags",
                    f"{len(tags)} Tag colour variants ({', '.join(sorted(tags))}): one neutral Tag, status colour only for status"))
    if tinted >= 6 and muted_text / tinted > 0.5:
        out.append(("WARN", str(path), "all-muted",
                    f"{muted_text} of {tinted} text colours are muted_foreground: primary content takes foreground"))
    return out


def cmd_lint(args):
    files = []
    for p in args.paths:
        p = Path(p)
        if not p.exists():
            print(f"LINT: no such path {p}")
            sys.exit(2)
        if not p.is_dir():
            files.append(p)
            continue
        for f in sorted(p.rglob("*.rs")):
            inside = [d for d in f.parents if p in d.parents]
            # Cargo tags its build directory; tests hold fixture strings, not UI. Only below the given path.
            built = any((d / "CACHEDIR.TAG").exists() for d in inside)
            test = any(d.name in ("tests", "benches") for d in inside) or re.fullmatch(r"tests?|.*_tests?|test_.*", f.stem)
            if not built and not test:
                files.append(f)
    if not files:
        print("LINT: FAIL (0 files: no .rs file under the given paths)")
        sys.exit(1)
    results = [r for f in files for r in lint_text(f, f.read_text(errors="replace"))]
    for level, where, rule, msg in results:
        print(f"{level} {where} [{rule}] {msg}")
    fails = sum(1 for r in results if r[0] == "FAIL")
    print(f"LINT: {'FAIL' if fails else 'PASS'} ({fails} fail, {len(results) - fails} warn, {len(files)} files)")
    sys.exit(1 if fails else 0)


def cmd_selftest(_args):
    """The smallest check that the lint and the colour maths still catch what they claim to."""
    def rules(src, name="x.rs"):
        return {(level, rule) for level, _, rule, _ in lint_text(Path(name), src)}

    bad = {
        'let a = format!("Welcome back, {}!", name);': "slop-copy",
        'div().child("✔ Saved")': "emoji-as-icon",
        'div().child("Empowering teams")': "slop-copy",
        'let c = Hsla { h: 0.5, s: 1., l: 0.5, a: 1. };': "raw-colour",
        'let c = try_parse_color("violet-500");': "raw-colour",
        'div().rounded_t_lg()': "stock-radius",
        'div().bg(gpui::opaque_grey(0.2, 1.0))': "raw-colour",
        'let c = "#C2410C";': "raw-hex",
        'div().child("TODO: write this")': "placeholder-copy",
    }
    for src, rule in bad.items():
        assert ("FAIL", rule) in rules(src), (src, rules(src))
    good = ['x.expect("placeholder row exists")', 't!("input.placeholder")', 'Link::new("placeholder-link")',
            'Column::new("todo", "TODO")', 'join("#beef")', 'div().child("Elevate your privileges to continue")',
            '/* "Welcome back" */ div()', 'log::info!("Loading...")', 'div().id(("row", ix))',
            'div().child("✔ Saved") // taste: allow emoji-as-icon', 'Kbd::label("⇧↵")']
    for src in good:
        assert not rules(src), (src, rules(src))
    for src in ('"⚠️ Could not save"', '"⚙️ Settings"', '"⚡ Fast mode"', '"ℹ️ Tip"'):
        assert ("FAIL", "emoji-as-icon") in rules(f"div().child({src})"), src
    for src in ('.label("▶ Play")', '.child("▼")', '.child("⋮")', '.label("Next →")'):
        assert ("FAIL", "glyph-as-icon") in rules("Button::new(\"b\")" + src), src
    for src in ("Oops! Something went wrong", "Unlock the power of your data", "Get started in seconds"):
        assert ("FAIL", "slop-copy") in rules(f'div().child("{src}")'), src
    assert not rules('div().child("Something went wrong: the disk is full")')
    assert not rules('div().child("Ctrl+↑")') and not rules('div().child("⌘K")')
    assert ("WARN", "glyph-symbol") in rules('div().child("♠")')
    mono = load("palettes.json")
    for pal in mono:
        for mode in ("light", "dark"):
            c = theme_colors(pal, mode, "ink-rule")
            assert len({c[f"chart.{i}"] for i in range(1, 6)}) == 5, (pal["id"], mode)
    assert ("WARN", "many-primaries") in rules('fn a() {\n b.primary();\n c.primary();\n}')
    pals, types = ({x["id"]: x for x in load(f)} for f in ("palettes.json", "type.json"))
    assert off_kind({"type": "plex"}, "library", pals, types) == [("type", "plex")]
    assert not off_kind({"type": "plex"}, "editor", pals, types)
    assert not off_kind({"type": "system"}, "library", pals, types)
    pal, typ = pals["kraft"], types["editorial"]
    deal = {"palette": "kraft", "type": "editorial", "radius": "sharp", "density": "regular",
            "signature": "ink-rule", "layout": "sidebar-document"}
    ts = build_theme_set("Probe", "library", pal, typ, deal)
    assert named_families(ts) == ["Newsreader 16pt", "Source Code Pro", "Source Sans 3"], named_families(ts)
    with tempfile.TemporaryDirectory() as tmp:
        assert check_fonts(ts, tmp, None)[0], "an empty fonts folder must fail"
        written = copy_fonts(named_families(ts), tmp)
        assert len(written) == 12 and (Path(tmp) / "newsreader" / "OFL.txt").is_file(), written
        f, w = check_fonts(ts, tmp, None)
        assert not f and w == ["font registration not verified: pass --src <dir> to look for the add_fonts( call"], (f, w)
        written[0].unlink()
        f, w = check_fonts(ts, tmp, None)
        assert not f and any("no file for weight 400" in x for x in w), (f, w)
        (Path(tmp) / "newsreader" / "Newsreader16pt-Medium.ttf").unlink()
        assert any("no file for weight 500" in x for x in check_fonts(ts, tmp, None)[0]), "the display weight must fail"
    assert "match the skill's bundle" in check_fonts(ts, None, None)[1][0]
    ts["themes"][0]["font.family"] = "Comic Neue"
    assert "not in the skill's bundle" in check_fonts(ts, None, None)[1][0]
    # Red Hat Mono's Medium and Quattro S's Bold carry a weight GPUI does not match them at.
    assert sorted(bundled()["Red Hat Mono"][1]) == [400, 600, 700] and sorted(bundled()["iA Writer Quattro S"][1]) == [400]
    assert font_needs(types["humanist-mono"])["iA Writer Quattro S"] == {400} and not font_needs(types["system"])
    assert abs(contrast("#FFFFFF", "#000000") - 21) < 0.01
    assert contrast(reach("#DDDDDD", "#000000", ["#FFFFFF"], 3.0), "#FFFFFF") >= 3.0
    print("SELFTEST: PASS")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("deal", help="deal a Tasteful Kit ThemeSet (light + dark) for an app kind")
    d.add_argument("--kind", required=True, choices=KINDS)
    d.add_argument("--name", help="theme set name; themes become '<name> Light' and '<name> Dark'")
    d.add_argument("--history", help="JSON history file so consecutive deals differ")
    d.add_argument("--seed", type=int)
    d.add_argument("--contrast", choices=["normal", "high"], default="normal",
                   help="high: 7:1 secondary text and 3:1 borders, for the high-contrast variant")
    d.add_argument("--out", help="write the ThemeSet here instead of stdout")
    pins = {"palette": [p["id"] for p in load("palettes.json")], "type": [t["id"] for t in load("type.json")],
            "radius": list(RADII), "density": list(DENSITY), "signature": list(SIGNATURES), "layout": list(LAYOUTS)}
    for fixed, choices in pins.items():
        d.add_argument(f"--{fixed}", choices=choices, help=f"pin the {fixed} instead of dealing it")
    d.set_defaults(fn=cmd_deal)
    st = sub.add_parser("strata", help="build the Simple system's ThemeSet with one of its accent tints")
    st.add_argument("--accent", default="steel",
                    choices=list(json.loads((SKILL / "systems/simple/palette.json").read_text())["tints"]))
    st.add_argument("--name", default="Strata")
    st.add_argument("--contrast", choices=["normal", "high"], default="normal")
    st.add_argument("--out")
    st.set_defaults(fn=cmd_strata)
    c = sub.add_parser("check", help="validate a Kit ThemeSet JSON: keys, hex, contrast, violet, radius")
    c.add_argument("theme")
    c.add_argument("--system", choices=["simple", "tasteful"], help="override the file's _gpui_taste.system")
    c.add_argument("--fonts", help="the app's folder of .ttf/.otf files: FAIL when a family the theme names is in none; "
                   "without it the names are only held to the skill's own bundle (WARN)")
    c.add_argument("--src", help="with --fonts: FAIL when no .rs file under this folder calls add_fonts(")
    c.set_defaults(fn=cmd_check)
    fo = sub.add_parser("fonts", help="copy the bundled OFL fonts a theme or pairing names into the app")
    src = fo.add_mutually_exclusive_group(required=True)
    src.add_argument("--theme", help="a ThemeSet: copies its UI, mono and display families")
    src.add_argument("--type", choices=pins["type"], help="a pairing id from library/type.json")
    fo.add_argument("--out", default="assets/fonts", help="the app's fonts folder; each family gets a subfolder")
    fo.add_argument("--rs-dir", default="src", help="the folder of the .rs file that calls add_fonts; "
                    "the printed include_bytes! paths are relative to it")
    fo.set_defaults(fn=cmd_fonts)
    cl = sub.add_parser("check-library", help="validate every palette and the bundled fonts in library/ and fonts/")
    cl.set_defaults(fn=cmd_check_library)
    li = sub.add_parser("lint", help="scan GPUI .rs files for design slop")
    li.add_argument("paths", nargs="+")
    li.set_defaults(fn=cmd_lint)
    sub.add_parser("selftest", help="assert the lint rules and colour maths on fixed probes").set_defaults(fn=cmd_selftest)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
