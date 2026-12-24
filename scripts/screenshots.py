#!/usr/bin/env python3
"""Render the README captures: a mock dashboard on each theme, in light and dark.

    pip install playwright pyyaml && playwright install chromium
    python scripts/screenshots.py

Captures: spring, summer, autumn, winter, valentine, st-patrick, easter, halloween, christmas,
new-year, birthday, lunar-new-year, diwali, ramadan, hanukkah, kings-day, pride, wedding and the calendar
holidays (saint-nicholas … holi), each -light and
-dark (screenshots/*.png). They render the still « Lite » version of each theme (same scenery, no
animation), so a capture only changes when the theme does.

Animations: the same dashboard on the animated version of each theme (screenshots/*-light.gif and
*-dark.gif). The scenery layers of `ha-panel-background` are drawn as inline SVGs placed like the
background, their SMIL clock paused and stepped frame by frame (`setCurrentTime`), so a GIF is
reproducible and only changes when the theme does. Needs ffmpeg.
"""

from __future__ import annotations

import base64
import itertools
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
THEMES = {
    "spring": "Seasons Spring",
    "summer": "Seasons Summer",
    "autumn": "Seasons Autumn",
    "winter": "Seasons Winter",
    "valentine": "Seasons Valentine",
    "st-patrick": "Seasons St Patrick",
    "easter": "Seasons Easter",
    "halloween": "Seasons Halloween",
    "christmas": "Seasons Christmas",
    "new-year": "Seasons New Year",
    "birthday": "Seasons Birthday",
    "lunar-new-year": "Seasons Lunar New Year",
    "diwali": "Seasons Diwali",
    "ramadan": "Seasons Ramadan",
    "hanukkah": "Seasons Hanukkah",
    "kings-day": "Seasons Kings Day",
    "pride": "Seasons Pride",
    "wedding": "Seasons Wedding",
    "saint-nicholas": "Seasons Saint Nicholas",
    "saint-lucy": "Seasons Saint Lucy",
    "epiphany": "Seasons Epiphany",
    "candlemas": "Seasons Candlemas",
    "carnival": "Seasons Carnival",
    "may-day": "Seasons May Day",
    "mothers-day": "Seasons Mothers Day",
    "fathers-day": "Seasons Fathers Day",
    "music-day": "Seasons Music Day",
    "bastille-day": "Seasons Bastille Day",
    "back-to-school": "Seasons Back To School",
    "oktoberfest": "Seasons Oktoberfest",
    "thanksgiving": "Seasons Thanksgiving",
    "day-of-the-dead": "Seasons Day Of The Dead",
    "holi": "Seasons Holi",
}

FPS, SECONDS, GIF_WIDTH = 8, 6, 560
# GIFs whose main animation needs another window — slug: (start, seconds, fps). Christmas: the part of
# Santa's 30 s ride where he flies over the free sky right of the cards, at full rate (the
# presentation video shows its 7th second, with the sleigh fully in view).
GIF_TIMING = {"christmas": (11, 16, 8)}
LAYER = re.compile(r' no-repeat fixed url\("https://[^"]*/scenery/(?P<file>[\w-]+\.svg)"\)')

ICONS = {
    "thermo": '<path d="M14 14V5a2 2 0 0 0-4 0v9a4 4 0 1 0 4 0z"/>',
    "bulb": '<path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/>',
    "blind": '<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M4 8h16M4 13h16"/>',
    "weather": '<path d="M7 18h10a4 4 0 0 0 0-8 6 6 0 0 0-11.5 1.5A3.3 3.3 0 0 0 7 18z"/>',
    "door": '<path d="M6 21V4h12v17M4 21h16M14 12h.01"/>',
    "plug": '<path d="M9 2v6M15 2v6M6 8h12v4a6 6 0 0 1-12 0zM12 18v4"/>',
}
TILES = [
    ("thermo", "green", "Living room", "21.5 °C · Comfort"),
    ("bulb", "amber", "Lights", "2 on"),
    ("blind", "blue", "Shutters", "Open"),
    ("weather", "cyan", "Tomorrow", "Clouds · 12 °C"),
    ("door", "grey", "Front door", "Closed"),
    ("plug", "amber", "Washing machine", "Running · 38 min"),
]
SCENES = ["Evening", "Morning", "Away", "All off"]


def variables(name: str, mode: str, lite: bool = True) -> dict:
    data = yaml.safe_load((ROOT / "themes" / "seasons.yaml").read_text())[name + (" Lite" if lite else "")]
    merged = {k: v for k, v in data.items() if k != "modes"}
    merged.update(data["modes"][mode])
    return merged


def _tokens(text: str) -> list[str]:
    """Split a CSS value on top-level spaces (not inside calc(), min()…)."""
    out, depth, cur = [], 0, ""
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if ch == " " and depth == 0:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    return out + ([cur] if cur else [])


_LAYER_IDS = itertools.count()


def _inline(place: str, file: str) -> str:
    """One background layer (`position / size`) as a fixed inline SVG placed the same way."""
    position, size = (part.strip() for part in place.split(" / "))
    svg = (ROOT / "scenery" / file).read_text()
    vb = [float(n) for n in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    width, height = _tokens(size)
    if width == "auto":
        width = f"calc({height} * {vb[2] / vb[3]:.5f})"
    if height == "auto":
        height = f"calc({width} * {vb[3] / vb[2]:.5f})"
    style, tokens, k = [f"width:{width}", f"height:{height}"], _tokens(position), 0
    while k < len(tokens):
        side, offset = tokens[k], "0"
        if k + 1 < len(tokens) and tokens[k + 1] not in ("left", "right", "top", "bottom", "center"):
            offset, k = tokens[k + 1], k + 1
        style.append("left:50%;transform:translateX(-50%)" if side == "center" else f"{side}:{offset}")
        k += 1
    # a stylesheet inside an inline SVG applies to the whole page: give each layer class names of its
    # own, or the motion layer would paint its shapes with the still layer's rules. (Scoping the rules
    # by an ancestor id would leave everything drawn by <use> black.)
    scope = f"l{next(_LAYER_IDS)}"
    svg = re.sub(r"<style>(.*?)</style>", lambda m: "<style>" + re.sub(r"(^|[}{])\.", rf"\1.{scope}", m.group(1)) + "</style>", svg, flags=re.S)
    svg = re.sub(r"(class=(['\"]))(.*?)\2", lambda m: m[1] + " ".join(scope + c for c in m[3].split()) + m[2], svg)
    return svg.replace("<svg ", f'<svg id="{scope}" class="layer" style="position:fixed;{";".join(style)}" ', 1)


def _data_uri(file: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode((ROOT / "scenery" / file).read_bytes()).decode()


def page(v: dict) -> str:
    """Mock dashboard: an animated theme's scenery is drawn as inline SVGs (see the module doc), a still
    one as images; both come from scenery/, not from the CDN (a new scene is only there once released)."""
    v, layers = dict(v), ""
    bg = v["ha-panel-background"]
    found = list(LAYER.finditer(bg))
    if not any("<animate" in (ROOT / "scenery" / m["file"]).read_text() for m in found):
        v["ha-panel-background"] = LAYER.sub(lambda m: f' no-repeat fixed url("{_data_uri(m["file"])}")', bg)
    else:
        start, parts = 0, []
        for m in found:
            parts.append(_inline(bg[start:m.start()].lstrip(", "), m["file"]))
            start = m.end()
        layers = "".join(reversed(parts))
        v["ha-panel-background"] = bg[found[-1].end():].lstrip(", ")
    css = ";".join(f"--{k}:{val}" for k, val in v.items())
    tiles = "".join(
        f'<div class="card tile"><span class="pastille" style="background:rgba(var(--rgb-{c}-color),.2);color:var(--{c}-color)">'
        f'<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[i]}</svg></span>'
        f'<span><b>{n}</b><small style="color:var(--{c}-color)">{s}</small></span></div>'
        for i, c, n, s in TILES
    )
    scenes = "".join(f'<span class="chip{" on" if k == 0 else ""}">{s}</span>' for k, s in enumerate(SCENES))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;height:100%}}
body{{{css};background:var(--ha-panel-background);font-family:Inter,Roboto,system-ui,sans-serif;color:var(--primary-text-color)}}
svg.layer{{z-index:0}} header,main{{position:relative;z-index:1}}
header{{height:56px;display:flex;align-items:center;padding:0 24px;font-size:20px;font-weight:500;
background:var(--app-header-background-color);color:var(--app-header-text-color);border-bottom:var(--app-header-border-bottom)}}
main{{padding:24px;max-width:780px;display:flex;flex-direction:column;gap:12px}}
h2{{margin:8px 0 0;font-size:15px;font-weight:600;color:var(--secondary-text-color)}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
.card{{background:var(--ha-card-background);border:var(--ha-card-border-width) solid var(--ha-card-border-color);
border-radius:var(--ha-card-border-radius);box-shadow:var(--ha-card-box-shadow);backdrop-filter:var(--ha-card-backdrop-filter, none)}}
.tile{{display:flex;align-items:center;gap:12px;padding:14px}}
.pastille{{width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex:none}}
.tile b{{display:block;font-size:15px;font-weight:600}} .tile small{{font-size:13px}}
.list{{padding:6px 16px}}
.row{{display:flex;align-items:center;justify-content:space-between;padding:10px 0;border-bottom:1px solid var(--divider-color);font-size:15px}}
.row:last-child{{border:0}} .row span{{color:var(--secondary-text-color);font-size:13px}}
.toggle{{width:36px;height:20px;border-radius:10px;background:var(--primary-color);position:relative}}
.toggle::after{{content:"";position:absolute;right:2px;top:2px;width:16px;height:16px;border-radius:50%;background:var(--text-primary-color)}}
.toggle.off{{background:var(--secondary-background-color);border:1px solid var(--divider-color)}}
.toggle.off::after{{left:2px;right:auto;background:var(--secondary-text-color)}}
.chips{{display:flex;gap:8px}}
.chip{{padding:10px 16px;border-radius:999px;font-size:14px;font-weight:600;background:var(--ha-card-background);
border:1px solid var(--ha-card-border-color);backdrop-filter:var(--ha-card-backdrop-filter, none)}}
.chip.on{{color:var(--primary-color);border-color:var(--primary-color)}}
</style></head><body>{layers}<header>Home</header><main>
<div class="grid">{tiles}</div>
<h2>Lighting</h2>
<div class="card list">
<div class="row">Kitchen <div class="toggle"></div></div>
<div class="row">Terrace <div class="toggle"></div></div>
<div class="row">Bedroom <div class="toggle off"></div></div>
</div>
<h2>Scenes</h2><div class="chips">{scenes}</div>
</main></body></html>"""


def main() -> None:
    out = ROOT / "screenshots"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--disable-partial-raster"])
        ctx = browser.new_context(viewport={"width": 1280, "height": 800})
        tab = ctx.new_page()
        only = sys.argv[1:]
        for slug, name in THEMES.items():
            if only and slug not in only:
                continue
            for mode in ("light", "dark"):
                tab.set_content(page(variables(name, mode)))
                tab.wait_for_timeout(300)
                tab.screenshot(path=str(out / f"{slug}-{mode}.png"))
                print(f"screenshots/{slug}-{mode}.png")
                gif(tab, page(variables(name, mode, lite=False)), out / f"{slug}-{mode}.gif",
                    *GIF_TIMING.get(slug, (0, SECONDS, FPS)))
                print(f"screenshots/{slug}-{mode}.gif")
        browser.close()


def gif(tab, html: str, path: Path, start: float = 0, seconds: int = SECONDS, fps: int = FPS) -> None:
    """Step the scenery's SMIL clock frame by frame and encode the frames as a looping GIF."""
    tab.set_content(html)
    tab.evaluate("document.querySelectorAll('svg.layer').forEach(s => s.pauseAnimations())")
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(fps * seconds):
            tab.evaluate("t => document.querySelectorAll('svg.layer').forEach(s => s.setCurrentTime(t))", start + i / fps)
            tab.screenshot(path=f"{tmp}/{i:03d}.png")
        scale = f"fps={fps},scale={GIF_WIDTH}:-1:flags=lanczos"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", f"{tmp}/%03d.png", "-vf",
                        f"{scale},split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];"
                        "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", str(path)], check=True)


if __name__ == "__main__":
    main()
