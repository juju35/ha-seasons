#!/usr/bin/env python3
"""Build themes/seasons.yaml from the palettes below and the scenery in scenery.py / christmas.py.

One theme per period — the four seasons, Valentine's Day, St Patrick's Day, Easter, Halloween,
Christmas, New Year and birthdays, plus Lunar New Year, Diwali, Ramadan and Eid, Hanukkah, King's
Day, Pride and weddings (festivals.py) — each with a
`light` and a `dark` mode, plus a still « Lite » twin for wall panels and low-power devices. The
scenery is SVG, written to scenery/ and loaded by `ha-panel-background` (the background Home
Assistant 2026.12+ paints behind every page) from the jsDelivr CDN: Home Assistant sends every theme
to every browser each time it opens, so the images stay out of the YAML and a browser only downloads
the scene it shows. The blueprint picks the theme of the day.

    python scripts/build_themes.py          # write themes/seasons.yaml and scenery/*.svg
    python scripts/build_themes.py --check  # fail if they are not up to date
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import birthday  # noqa: E402
import christmas  # noqa: E402
import festivals  # noqa: E402
import holidays  # noqa: E402
import new_year  # noqa: E402

import scenery  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "themes" / "seasons.yaml"
SCENERY = ROOT / "scenery"
CDN = "https://cdn.jsdelivr.net/gh/juju35/ha-seasons@v{version}/scenery/{file}"
MAX_KIB = 1024  # the YAML goes whole to every browser: no image may slip back into it

# Status palettes of the ha-* cards (same as ha-neutral / ha-christmas): >= 4.5:1 as text on
# the cards and inner tiles of every theme below, checked here and by the Validate workflow.
STATUS = {
    "light": {
        "green": "#1a7a3d", "amber": "#945f09", "orange": "#a95204", "yellow": "#826705",
        "blue": "#2360e8", "light-blue": "#176db5", "cyan": "#077489", "teal": "#05786a",
        "purple": "#7c4dcc", "deep-purple": "#6741b8", "red": "#c53030", "grey": "#666b73",
    },
    "dark": {
        "green": "#5fd08a", "amber": "#f2b84b", "orange": "#ffa05a", "yellow": "#e8cf5a",
        "blue": "#86baff", "light-blue": "#8bd0ff", "cyan": "#5cc8e0", "teal": "#4fd1bd",
        "purple": "#d0bfff", "deep-purple": "#bdabff", "red": "#ff9c98", "grey": "#b2b8be",
    },
}
SEMANTIC = {"success": "green", "warning": "amber", "error": "red", "info": "blue"}

# The app header and the side panel stay as in ha-neutral: the theme does not restyle headers
# (ha-dashboard-header banners keep their own look).
HEADER = {
    "light": {"bg": "#f7f8f9", "text": "#1c1e21", "border": "#e1e4e8", "icon": "#6b7078"},
    "dark": {"bg": "#1a1d20", "text": "#e8eaed", "border": "#2c3035", "icon": "#9aa0a6"},
}


def surfaces(page, accent, text, secondary, tint, card_dark=None, border=None):
    """Light: white cards on a tinted page. Dark: translucent cards (`card_dark`, rgba) on a night page."""
    return {"page": page, "accent": accent, "text": text, "secondary": secondary,
            "tile": tint, "card_dark": card_dark, "border": border}


# ---------------------------------------------------------------------------------------------
# Themes: surfaces of each mode; the scenery comes from scenery.py (christmas.py for Christmas).
# ---------------------------------------------------------------------------------------------
THEMES = {
    "Seasons Spring": {
        "scene": scenery.SCENES["spring"],
        "light": surfaces(["#cfe7f6", "#e6f3ec", "#f1f7e6"], "#b0336a", "#1c2520", "#4e5c53", "#f1f6f2", border="#dce7e0"),
        "dark": surfaces(["#0c1a2a", "#142a2c", "#1b3527"], "#f4a3c4", "#eef3ef", "#a8b6ad", None, "rgba(18, 32, 30, 0.92)"),
    },
    "Seasons Summer": {
        "scene": scenery.SCENES["summer"],
        "light": surfaces(["#8fd0f2", "#c4e8f6", "#fff0cf"], "#a14f00", "#2a2216", "#5e5240", "#f8f4ea", border="#e7e0cf"),
        "dark": surfaces(["#0b1830", "#17284a", "#2a3556"], "#f5c46b", "#f3eee4", "#b9ae9c", None, "rgba(16, 26, 46, 0.92)"),
    },
    "Seasons Autumn": {
        "scene": scenery.SCENES["autumn"],
        "light": surfaces(["#f2d3ad", "#f6e4cc", "#efe1cc"], "#a8431a", "#2b1e14", "#62503f", "#f8f2ea", border="#eadfce"),
        "dark": surfaces(["#1c1430", "#33213a", "#4a2c2c"], "#f09a62", "#f4ece3", "#bcaa98", None, "rgba(34, 24, 30, 0.92)"),
    },
    "Seasons Winter": {
        "scene": scenery.SCENES["winter"],
        "light": surfaces(["#c9dbee", "#e3ecf6", "#f4f7fb"], "#245f96", "#17212b", "#4c5b69", "#f1f5fa", border="#dbe3ee"),
        "dark": surfaces(["#070e1c", "#111d33", "#1c2b45"], "#8ec2f2", "#edf2f7", "#a6b3c1", None, "rgba(16, 24, 40, 0.92)"),
    },
    "Seasons Valentine": {
        "scene": scenery.SCENES["valentine"],
        "light": surfaces(["#f9d4de", "#fce8ee", "#f6eee8"], "#c0264e", "#2a1a20", "#664f58", "#fbf2f4", border="#f0dce2"),
        "dark": surfaces(["#170d1e", "#25122a", "#331a30"], "#ff8fab", "#f8eef2", "#c0aab4", None, "rgba(36, 18, 34, 0.92)"),
    },
    "Seasons St Patrick": {
        "scene": scenery.SCENES["st-patrick"],
        "light": surfaces(["#cfe8f0", "#e4f2e6", "#eaf4dc"], "#137a3c", "#16241b", "#4b5e51", "#f0f6f1", border="#d8e6dc"),
        "dark": surfaces(["#08161c", "#0f2622", "#14321f"], "#6fdc8c", "#eef5ef", "#a6b8ab", None, "rgba(14, 32, 26, 0.92)"),
    },
    "Seasons Easter": {
        "scene": scenery.SCENES["easter"],
        "light": surfaces(["#e6dcf6", "#f1ecfa", "#eef6e6"], "#7247b0", "#221d2e", "#564f66", "#f4f1fa", border="#e3dcef"),
        "dark": surfaces(["#141026", "#1e1a34", "#1d2e26"], "#c9aef2", "#f2eff8", "#b0a8c2", None, "rgba(28, 24, 44, 0.92)"),
    },
    "Seasons Halloween": {
        "scene": scenery.SCENES["halloween"],
        "light": surfaces(["#f2b08a", "#d98e8a", "#a07aa4"], "#a3420a", "#2a1c26", "#5f4c58", "#f8f1f3", border="#ead9de"),
        "dark": surfaces(["#0c0816", "#1a1028", "#2a1630"], "#ffa04a", "#f5eef3", "#bcaab8", None, "rgba(28, 18, 36, 0.92)"),
    },
    "Seasons Christmas": {
        "scene": None,  # Starry Night layers from christmas.py
        "light": surfaces(["#e4ecf8", "#c9d6ee", "#b4c4e3"], "#0f6b4a", "#17203a", "#556079", "#eef2f9", border="#dbe3f0"),
        "dark": surfaces(["#0a1230", "#15214a", "#1d2b5c"], "#6fd3a8", "#eef2ff", "#b6c0dc", "#242d4e", "rgba(22, 32, 66, 0.9)"),
    },
    "Seasons New Year": {
        "scene": new_year.new_year,
        "light": surfaces(["#f3c5a6", "#d3a9cf", "#9a8fca"], "#8a5a00", "#1c1a30", "#504d6a", "#f5f2f8", border="#e2dcef"),
        "dark": surfaces(["#05071a", "#110f30", "#241c48"], "#f5c94e", "#f4f2fb", "#ada8c8", None, "rgba(20, 16, 44, 0.92)"),
    },
    "Seasons Birthday": {
        "scene": birthday.birthday,
        "light": surfaces(["#fde3ec", "#fdf0e4", "#fbe9d8"], "#c0306a", "#2a1c24", "#64505a", "#fbf3f5", border="#f0dfe4"),
        "dark": surfaces(["#140f2a", "#1f1838", "#2a2042"], "#ff8fb4", "#f6f0fa", "#b8aec8", None, "rgba(28, 22, 48, 0.92)"),
    },
    # Optional holidays (festivals.py), each switched on in the blueprint
    "Seasons Lunar New Year": {
        "scene": festivals.SCENES["lunar-new-year"],
        "light": surfaces(["#f6e9d6", "#f3d6b8", "#eec29c"], "#0f6b4a", "#2a1c16", "#5e4c40", "#f8f2ea", border="#eadfce"),
        "dark": surfaces(["#0e0816", "#24101e", "#45181e"], "#e8c35a", "#f6eee8", "#c0aca4", None, "rgba(34, 16, 26, 0.92)"),
    },
    "Seasons Diwali": {
        "scene": festivals.SCENES["diwali"],
        "light": surfaces(["#fbe6c8", "#f8c696", "#f2a676"], "#a3420a", "#2a1c14", "#62503f", "#f8f2ea", border="#eadfce"),
        "dark": surfaces(["#0b0824", "#211444", "#4a2046"], "#ffb060", "#f6eef4", "#c0aec0", None, "rgba(28, 18, 48, 0.92)"),
    },
    "Seasons Ramadan": {
        "scene": festivals.SCENES["ramadan"],
        "light": surfaces(["#f6e6c4", "#f2c890", "#e8a46a"], "#05705f", "#241c14", "#5e5040", "#f8f4ea", border="#e7e0cf"),
        "dark": surfaces(["#060a22", "#131a46", "#2c2654"], "#e8c46a", "#f2f0fa", "#b4b0cc", None, "rgba(18, 20, 50, 0.92)"),
    },
    "Seasons Hanukkah": {
        "scene": festivals.SCENES["hanukkah"],
        "light": surfaces(["#d8e4f2", "#e6edf6", "#f3e6dc"], "#2155c8", "#17212b", "#4c5b69", "#f1f5fa", border="#dbe3ee"),
        "dark": surfaces(["#070f2c", "#142450", "#2a3260"], "#8ab8ff", "#edf2f7", "#a6b3c1", None, "rgba(16, 24, 52, 0.92)"),
    },
    "Seasons Kings Day": {
        "scene": festivals.SCENES["kings-day"],
        "light": surfaces(["#8fc4ee", "#c6e1f6", "#eef6fc"], "#a84800", "#1c2330", "#4e5866", "#f3f6f9", border="#dde4ec"),
        "dark": surfaces(["#141236", "#3a2452", "#8a4a48"], "#ffa05a", "#f4eef2", "#bcaab8", None, "rgba(28, 20, 44, 0.92)"),
    },
    "Seasons Pride": {
        "scene": festivals.SCENES["pride"],
        "light": surfaces(["#7fb8ee", "#b8daf6", "#e8f3fb"], "#6741b8", "#1c2030", "#4e5468", "#f3f4fa", border="#dfe2ee"),
        "dark": surfaces(["#0a0a24", "#1e1640", "#3a2050"], "#c8b4ff", "#f2f0fa", "#b4aec8", None, "rgba(20, 16, 44, 0.92)"),
    },
    "Seasons Wedding": {
        "scene": festivals.SCENES["wedding"],
        "light": surfaces(["#c4def2", "#e6eef4", "#f8eee2"], "#94506a", "#24202a", "#5a5260", "#f6f3f5", border="#e6dfe4"),
        "dark": surfaces(["#0e1428", "#24244a", "#6a3e54"], "#f0b0c8", "#f6f0f4", "#bcb0bc", None, "rgba(24, 22, 44, 0.92)"),
    },
    # Calendar holidays (holidays.py), each switched on in the blueprint
    "Seasons Saint Nicholas": {
        "scene": holidays.SCENES["saint-nicholas"],
        "light": surfaces(["#c9d8ea", "#e4ebf3", "#f4e2d2"], "#8a5a00", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#080e2a", "#18224a", "#33295a"], "#f2c45a", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Saint Lucy": {
        "scene": holidays.SCENES["saint-lucy"],
        "light": surfaces(["#7a96c8", "#b0c4e4", "#f0d8d0"], "#7a4a00", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#040a22", "#10204a", "#243262"], "#f2c45a", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Epiphany": {
        "scene": holidays.SCENES["epiphany"],
        "light": surfaces(["#f3e6d2", "#ecdcc4", "#e8d8c0"], "#8a5a00", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#3a2e40", "#342838", "#2a2030"], "#f2c45a", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Candlemas": {
        "scene": holidays.SCENES["candlemas"],
        "light": surfaces(["#eef0f0", "#e6e8ea", "#dfe2e4"], "#9a5200", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#2a3040", "#262a3a", "#20242f"], "#f2c45a", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Carnival": {
        "scene": holidays.SCENES["carnival"],
        "light": surfaces(["#78b8ec", "#bcdcf4", "#f4eee0"], "#7a3fb0", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#08102c", "#1a2450", "#3a3260"], "#c8a0ff", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons May Day": {
        "scene": holidays.SCENES["may-day"],
        "light": surfaces(["#9ccaf0", "#d4eaf8", "#f6f4e6"], "#2a7a3a", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#08102c", "#1a2450", "#3a3260"], "#8ad89a", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Mothers Day": {
        "scene": holidays.SCENES["mothers-day"],
        "light": surfaces(["#a8d0f0", "#e0eef8", "#fbf0ea"], "#b0336a", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#08102c", "#1a2450", "#3a3260"], "#f0a0c0", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Fathers Day": {
        "scene": holidays.SCENES["fathers-day"],
        "light": surfaces(["#f2b47a", "#f8d6a8", "#fbeacc"], "#1e5a8a", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#0a1030", "#1e2a58", "#4a3a6a"], "#8ac0ff", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Music Day": {
        "scene": holidays.SCENES["music-day"],
        "light": surfaces(["#f0a878", "#f6cca0", "#fbe4c0"], "#6a2a9a", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#0c0e30", "#2a2050", "#5a3a5a"], "#ffb060", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Bastille Day": {
        "scene": holidays.SCENES["bastille-day"],
        "light": surfaces(["#6aaae8", "#b4d8f4", "#eef4f8"], "#1e4ab8", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#08102c", "#1a2450", "#3a3260"], "#8ab8ff", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Back To School": {
        "scene": holidays.SCENES["back-to-school"],
        "light": surfaces(["#88bce8", "#c4dff4", "#eef4f0"], "#1e5aa8", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#08102c", "#1a2450", "#3a3260"], "#8ab8ff", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Oktoberfest": {
        "scene": holidays.SCENES["oktoberfest"],
        "light": surfaces(["#78b4ec", "#bcdcf4", "#f2f2ea"], "#1e5aa8", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#08102c", "#1a2450", "#3a3260"], "#8ab8ff", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Thanksgiving": {
        "scene": holidays.SCENES["thanksgiving"],
        "light": surfaces(["#efe0c8", "#e6d4b8", "#e0cca8"], "#a3420a", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#3a2c28", "#342622", "#2a1e1a"], "#ffb060", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Day Of The Dead": {
        "scene": holidays.SCENES["day-of-the-dead"],
        "light": surfaces(["#5aa8e8", "#a8d4f4", "#f8e4c8"], "#a3420a", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#0a0a2a", "#24184a", "#4a2a4a"], "#ffb060", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
    "Seasons Holi": {
        "scene": holidays.SCENES["holi"],
        "light": surfaces(["#7ab8ec", "#c0def4", "#fbecd8"], "#a0206a", "#1c2230", "#4e5866", "#f3f5f9", border="#dde3ec"),
        "dark": surfaces(["#08102c", "#1a2450", "#3a3260"], "#ff8ac0", "#f2f0f6", "#b4b0c4", None, "rgba(20, 22, 50, 0.92)"),
    },
}


# ---------------------------------------------------------------------------------------------
# Colors
# ---------------------------------------------------------------------------------------------
def _parse(c: str) -> list[float]:
    c = c.strip()
    if c.startswith("#"):
        return [int(c[i:i + 2], 16) for i in (1, 3, 5)] + [1.0]
    p = [float(x) for x in c[c.index("(") + 1:c.index(")")].split(",")]
    return p[:3] + [p[3] if len(p) > 3 else 1.0]


def _over(fg: list[float], bg: list[float]) -> list[float]:
    return [fg[i] * fg[3] + bg[i] * (1 - fg[3]) for i in range(3)] + [1.0]


def _hex(c: list[float]) -> str:
    return "#" + "".join(f"{round(v):02x}" for v in c[:3])


def _ratio(a: list[float], b: list[float]) -> float:
    def lum(c: list[float]) -> float:
        ch = [x / 255 for x in c[:3]]
        ch = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def rgb(color: str) -> str:
    return ", ".join(str(int(color[i:i + 2], 16)) for i in (1, 3, 5))


def resolved(mode: str, v: dict) -> dict:
    """Card, tile, dialog, border and shadow of one mode, derived from its surfaces."""
    if mode == "light":
        return dict(v, card="#ffffff", dialog="#ffffff", card_border=v["border"],
                    shadow="0 4px 16px rgba(30, 40, 60, 0.10)", blur=None)
    card = v["card_dark"]
    tile = v["tile"] or _hex(_over(_parse(card), _parse(v["page"][1])))
    dialog = card.rsplit(",", 1)[0] + ", 0.96)"
    return dict(v, card=card, tile=tile, dialog=dialog, card_border="rgba(255, 255, 255, 0.10)",
                shadow="0 8px 24px rgba(0, 0, 0, 0.35)", blur="blur(10px)")


# ---------------------------------------------------------------------------------------------
# Readability over the scenery
# ---------------------------------------------------------------------------------------------
def large_shapes(name: str, mode: str) -> list[str]:
    """Large colors of the scenery a card may sit on: registered by the scene itself (big()), or,
    for the Starry Night of ha-christmas, its moon, snowy ground and tree."""
    scene = THEMES[name]["scene"]
    if scene is not None:
        return scenery.large_shapes(scene, mode == "dark")
    v = christmas.STARRY_NIGHT[mode]
    return [v["sky"]["moon"], *(v["ground"][k] for k in ("far", "back", "front", "shade")), christmas.GREENS["mid"]]


def scenery_errors() -> list[str]:
    """Tiles must be opaque (panels lay them straight on the page, over the scenery). Every status
    color, the text, the secondary text and the accent must read (4.5:1 as text, 3:1 as an icon on
    its 20 % pastille) on the card and its inner tile, where the card sits over the page gradient
    and over the large shapes of the scenery."""
    errors = []
    for name, t in THEMES.items():
        for mode in ("light", "dark"):
            v = resolved(mode, t[mode])
            backs = {f"page {c}": _parse(c) for c in v["page"]}
            backs.update({f"scenery {c}": _parse(c) for c in large_shapes(name, mode)})
            card, tile = _parse(v["card"]), _parse(v["tile"])
            if tile[3] != 1:
                errors.append(f"{name} {mode}: tile {v['tile']} must be an opaque #rrggbb color")
            colors = dict(STATUS[mode], secondary=v["secondary"], text=v["text"], accent=v["accent"])
            for where, back in backs.items():
                c = _over(card, back)
                for surface, bg in (("card", c), ("tile", _over(tile, c))):
                    for key, col in colors.items():
                        fg = _parse(col)
                        text = _ratio(fg, bg)
                        if text < 4.5:
                            errors.append(f"{name} {mode}: {key} {col} is {text:.2f}:1 on the {surface} over the {where} (< 4.5:1)")
                        if key in STATUS[mode] and _ratio(fg, _over(fg[:3] + [0.2], bg)) < 3:
                            errors.append(f"{name} {mode}: {key} {col} icon below 3:1 on its pastille, {surface} over the {where}")
    return errors


# ---------------------------------------------------------------------------------------------
# Theme YAML
# ---------------------------------------------------------------------------------------------
def _git(*args: str) -> str:
    done = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=False)
    return done.stdout if done.returncode == 0 else ""


class Images:
    """The scenery files of a build and their addresses. An address names the release in which the
    file last changed: browsers keep it for a year, and an update of the theme only makes them
    download again the scenes it redraws."""

    def __init__(self) -> None:
        self.files: dict[str, str] = {}
        self.errors: list[str] = []
        self.current = re.search(r"^## (\d+\.\d+\.\d+)", (ROOT / "CHANGELOG.md").read_text(), re.M)[1]
        published = OUT.read_text() if OUT.is_file() else ""
        self.versions = {file: version for version, file in re.findall(r"@v([\d.]+)/scenery/([\w-]+\.svg)", published)}
        self.released = {tag: self._blobs(tag) for tag in _git("tag", "-l", "v*").split()
                         if tag[1:] in {self.current, *self.versions.values()}}
        self.has_tags = bool(_git("tag", "-l", "v*"))
        if not self.has_tags:
            print("no release tag here, scenery addresses not verified: run git fetch --tags", file=sys.stderr)

    @staticmethod
    def _blobs(tag: str) -> dict[str, str]:
        """Git blob of each scenery file in a release."""
        lines = _git("ls-tree", f"refs/tags/{tag}:scenery").splitlines()
        return {file: meta.split()[2] for meta, file in (line.split("\t") for line in lines)}

    def url(self, name: str, svg: str) -> str:
        file = f"{name}.svg"
        lost = set(re.findall(r"""(?:url\(#|href=["']#)([^)"']+)""", svg)) - set(re.findall(r"""\bid=["']([^"']+)""", svg))
        if lost:
            self.errors.append(f"scenery/{file} uses {', '.join(sorted(lost))}, declared nowhere in it")
        if self.files.setdefault(file, svg) != svg:
            raise ValueError(f"two different drawings are named {file}")
        path = SCENERY / file
        version = self.versions.get(file, self.current)
        if not self._holds(version, file, svg) or not path.is_file() or path.read_text() != svg:
            version = self.current
            if not self._holds(version, file, svg):
                self.errors.append(f"scenery/{file} changed since v{version} was released: bump the version in CHANGELOG.md, then rebuild")
        return CDN.format(version=version, file=file)

    def _holds(self, version: str, file: str, svg: str) -> bool:
        """Whether that release serves this very drawing. The version being prepared will; an older one
        without a tag was never released on its own, and never will be: its address leads nowhere."""
        if f"v{version}" not in self.released:
            return version == self.current or not self.has_tags
        data = svg.encode()
        blob = hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()
        return self.released[f"v{version}"].get(file) == blob


def background(name: str, mode: str, v: dict, animated: bool, images: Images) -> str:
    """Scenery layers over the page gradient, all fixed to the window.

    A seasonal scene is two images: the still landscape, and on top a light layer holding only what
    moves, so the browser redraws that small layer — not the whole landscape — at every frame. The
    Lite themes use one still image with everything. Scenes fill the window, anchored bottom-right
    (`xMaxYMax slice` in the SVG), so their subject stays in view on a phone."""
    page = v["page"]
    gradient = f"linear-gradient(180deg, {page[0]} 0%, {page[1]} 60%, {page[2]} 100%) fixed"
    scene = THEMES[name]["scene"]
    slug = f"{name.removeprefix('Seasons ').lower().replace(' ', '-')}-{mode}"
    if scene is None:
        return ", ".join(christmas.layers(mode, animated, lambda part, svg: images.url(f"{slug}-{part}", svg)) + [gradient])
    layers = [(part, scenery.render(scene, mode == "dark", part)) for part in (("motion", "base") if animated else ("all",))]
    return ", ".join([f'left top / 100vw 100vh no-repeat fixed url("{images.url(f"{slug}-{part}", svg)}")' for part, svg in layers if svg]
                     + [gradient])


def mode_block(name: str, mode: str, v: dict, animated: bool, images: Images) -> list[str]:
    s, h, a = STATUS[mode], HEADER[mode], v["accent"]
    on_accent = "#ffffff" if mode == "light" else "#1a1420"
    rows = [
        ("# Accent of the period", None),
        ("primary-color", a), ("accent-color", a), ("rgb-primary-color", rgb(a)), ("rgb-accent-color", rgb(a)),
        ("# Every page (dashboards, Settings, side panels): the period's scenery over a gradient"
         + ("" if animated else " — still, no animation"), None),
        ("ha-panel-background", background(name, mode, v, animated, images)),
        ("# Dashboards: transparent, so the panel background shows (one painted layer, not two)", None),
        ("lovelace-background", "transparent"),
        ("primary-background-color", v["page"][1]),
        ("secondary-background-color", v["tile"]),
        ("# Cards and dialogs", None),
        ("card-background-color", v["card"] if v["card"].startswith("#") else v["dialog"]),
        ("ha-card-background", v["card"]), ("ha-card-border-color", v["card_border"]),
        ("ha-card-box-shadow", v["shadow"]), ("divider-color", v["card_border"]),
        ("ha-dialog-surface-background", v["dialog"]),
        ("mdc-dialog-scrim-color", "rgba(0, 0, 0, 0.32)" if mode == "light" else "rgba(0, 0, 0, 0.6)"),
    ]
    if v.get("blur"):
        rows.append(("ha-card-backdrop-filter", v["blur"]))
        rows.append(("dialog-backdrop-filter", "blur(14px) saturate(140%)"))
    rows += [
        ("# Text and icons", None),
        ("primary-text-color", v["text"]), ("secondary-text-color", v["secondary"]),
        ("text-primary-color", on_accent), ("rgb-primary-text-color", rgb(v["text"])),
        ("rgb-text-primary-color", rgb(on_accent)), ("disabled-text-color", "#a3a8af" if mode == "light" else "#5f656c"),
        ("state-icon-color", v["secondary"]), ("state-icon-active-color", s["amber"]),
        ("# App header and side panel: unchanged, as in ha-neutral", None),
        ("app-header-background-color", h["bg"]), ("app-header-text-color", h["text"]),
        ("app-header-border-bottom", f"1px solid {h['border']}"),
        ("sidebar-background-color", h["bg"]), ("sidebar-text-color", h["text"]),
        ("sidebar-icon-color", h["icon"]), ("sidebar-selected-text-color", a), ("sidebar-selected-icon-color", a),
        ("# Status palette of the ha-* cards (green OK, amber active, blue open, cyan cold, purple media, red alert, gray idle)", None),
    ]
    rows += [(f"{k}-color", c) for k, c in s.items()]
    rows += [(f"{k}-color", s[base]) for k, base in SEMANTIC.items()]
    rows += [(f"rgb-{k}-color", rgb(c)) for k, c in s.items()]
    rows += [(f"rgb-{k}-color", rgb(s[base])) for k, base in SEMANTIC.items()]
    out = [f"    {mode}:"]
    for key, value in rows:
        if value is None:
            out.append(f"      {key}")
        else:
            out.append(f"      {key}: '{str(value).replace(chr(39), chr(39) * 2)}'")
    return out


def build(images: Images) -> str:
    lines = [
        "# Generated by scripts/build_themes.py — edit the script, not this file.",
        "# Seasonal themes for Home Assistant: spring, summer, autumn, winter, Valentine's Day, St Patrick's",
        "# Day, Easter, Halloween, Christmas, New Year, birthdays, Lunar New Year, Diwali, Ramadan and Eid,",
        "# Hanukkah, King's Day, Pride and weddings, light and dark, each animated and as a",
        "# still « Lite » version. The blueprint",
        "# (blueprints/automation/juju35/ha-seasons.yaml) switches to the theme of the day.",
    ]
    for name, t in THEMES.items():
        for animated in (True, False):
            lines += [
                f"{name}{'' if animated else ' Lite'}:",
                "  ha-card-border-radius: '14px'",
                "  ha-card-border-width: '1px'",
                "  mdc-shape-medium: '14px'",
                "  ha-dialog-border-radius: '16px'",
                "  modes:",
            ]
            for mode in ("light", "dark"):
                lines += mode_block(name, mode, resolved(mode, t[mode]), animated, images)
    return "\n".join(lines) + "\n"


def main() -> int:
    images = Images()
    text = build(images)
    errors = scenery_errors() + images.errors
    if len(text) > MAX_KIB * 1024:
        errors.append(f"{OUT.name} is {len(text) // 1024} KiB (> {MAX_KIB} KiB): Home Assistant sends it whole to every browser")
    for error in errors:
        print(f"::error::{error}", file=sys.stderr)
    built = {OUT: text, **{SCENERY / file: svg for file, svg in images.files.items()}}
    orphans = sorted(set(SCENERY.glob("*")) - set(built))
    if "--check" in sys.argv:
        stale = [path for path, content in built.items() if not path.is_file() or path.read_text() != content] + orphans
        for path in stale:
            print(f"{path.relative_to(ROOT)} is not up to date: run python scripts/build_themes.py", file=sys.stderr)
        return 1 if stale or errors else 0
    if errors:
        return 1
    for path, content in built.items():
        path.parent.mkdir(exist_ok=True)
        path.write_text(content)
    for path in orphans:
        path.unlink()
    print(f"wrote {OUT.relative_to(ROOT)} ({len(text) // 1024} KiB) and {len(images.files)} files in {SCENERY.name}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
