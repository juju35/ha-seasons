"""Christmas scenery: the « Starry Night » look of ha-christmas — Santa's sleigh crossing the sky,
the decorated tree with twinkling lights, falling snow and snowy hills.

Copied from juju35/ha-christmas (scripts/build_themes.py) on purpose: ha-* repositories stay
independent, with no code shared between them. Keep it in step by hand when ha-christmas changes.
"""

from __future__ import annotations

import math
import random
from itertools import pairwise
from urllib.parse import quote

# Christmas Starry Night, as in ha-christmas.
STARRY_NIGHT = {
    "light": {
        "sky": {"stars": False, "moon": "#ffffff", "moon_opacity": 0.6, "snow": "#ffffff",
                "snow_opacity": 0.9, "sleigh": "color"},
        "tree": {"trunk": "#6b3f1f",
                 "garland": "#e9b949", "lights": ["#ffc61a", "#e8344a", "#2b8ae6"],
                 "balls": ["#c8102e", "#e0a526"], "star": "#f2b51d", "drift": "#ffffff"},
        "ground": {"far": "#d9e4f5", "back": "#eaf0fb", "front": "#ffffff", "shade": "#c3d2ec",
                   "hollow": "#9fb5dc", "wood": "#93abc9", "fir": "#2f5d4c"},
    },
    "dark": {
        "sky": {"stars": True, "moon": "#fdf3c6", "moon_opacity": 1, "snow": "#ffffff",
                "snow_opacity": 0.6, "sleigh": "color"},
        "tree": {"trunk": "#6b3f1f",
                 "garland": "#f6d36b", "lights": ["#ffd34d", "#ff5a5a", "#7dd3fc"],
                 "balls": ["#d62839", "#e9b949"], "star": "#ffd34d", "drift": "#dfe6f4"},
        "ground": {"far": "#6f80ad", "back": "#a3b2d5", "front": "#dbe3f3", "shade": "#7f90bd",
                   "hollow": "#5f71a3", "wood": "#2a3a66", "fir": "#1b3a3c"},
    },
}


def twinkle(delay: float, dur: float = 1.6, animated: bool = True) -> str:
    if not animated:
        return ""
    return (f'<animate attributeName="opacity" values="1;0.2;1" dur="{dur}s" '
            f'begin="{delay}s" repeatCount="indefinite"/>')


SLEIGH_COLORS = {
    "fur": "#8a5a33", "belly": "#c89a6a", "antler": "#d9b98c", "hoof": "#3b2a1c",
    "harness": "#b3122a", "bell": "#f2c14e", "body": "#d62839", "body_dark": "#9e1426",
    "gold": "#f2c14e", "runner": "#e9b949", "coat": "#d62839", "coat_dark": "#a3172b",
    "fur_white": "#ffffff", "skin": "#f5cba7", "cheek": "#f08a8a", "beard": "#ffffff",
    "belt": "#2b1b14", "mitten": "#1f6b3a", "sack": "#8b5e3c", "sack_dark": "#6e4729",
    "gift1": "#2f9e5b", "gift2": "#3b82f6", "ribbon": "#f2c14e", "eye": "#2b1b14",
    "rein": "#f2c14e", "sparkle": "#ffe08a",
    "fur_dark": "#6a4226", "antler_dark": "#a88a5c", "nose_pink": "#e88a8a", "brow": "#f2f2f2",
    "wood": "#7a4a22", "lantern": "#ffd76a", "mane": "#e8dcc4",
}


def _limb(pts: list[tuple[float, float]], widths: list[float]) -> str:
    """A tapered limb through its joints: a filled outline offset either side of the bones."""
    import math
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        ax, ay = pts[max(0, i - 1)]
        bx, by = pts[min(len(pts) - 1, i + 1)]
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n * widths[i] / 2, dx / n * widths[i] / 2
        left.append(f"{x + nx:.1f} {y + ny:.1f}")
        right.append(f"{x - nx:.1f} {y - ny:.1f}")
    return "M" + "L".join(left + right[::-1]) + "Z"


def _reindeer(c: dict, x: float, y: float, rudolph: bool, animated: bool, phase: float) -> str:
    """A flying reindeer facing right, about 75 x 65 units: a heavy body with a shoulder hump,
    a thick neck with a creamy shaggy mane, a long head and broad muzzle, sweeping antlers with
    palmate brow tines, long slender legs with knees, hocks and big hooves (a galloping stride
    when animated), a red harness with gold bells."""
    w = [6.4, 4.2, 2.6, 2.2]

    def stride(front, hind) -> str:
        far = "".join(_limb(p, w) for p in (front[1], hind[1]))
        near = "".join(_limb(p, w) for p in (front[0], hind[0]))
        hooves = "".join(f"M{p[-1][0]:g} {p[-1][1]:g}h1.6" for p in front + hind)
        return (f'<path d="{far}" fill="{c["fur_dark"]}"/><path d="{near}" fill="{c["fur"]}"/>'
                f'<path d="{hooves}" stroke="{c["hoof"]}" stroke-width="2.8" stroke-linecap="round"/>')
    reach = stride(([(46, 29), (51, 36), (58, 38), (63, 37)], [(42, 31), (46, 38), (53, 41), (57, 41)]),
                   ([(16, 28), (11, 34), (4, 34), (-2, 32)], [(20, 30), (14, 37), (7, 38), (2, 37)]))
    gather = stride(([(46, 29), (49, 37), (46, 43), (50, 47)], [(42, 31), (44, 39), (40, 44), (44, 48)]),
                    ([(16, 28), (19, 36), (15, 42), (19, 47)], [(20, 30), (24, 37), (21, 43), (25, 48)]))
    if animated:
        gait = (f'<g>{reach}<animate attributeName="opacity" values="1;0" dur="0.7s" begin="{phase}s" calcMode="discrete" repeatCount="indefinite"/></g>'
                f'<g opacity="0">{gather}<animate attributeName="opacity" values="0;1" dur="0.7s" begin="{phase}s" calcMode="discrete" repeatCount="indefinite"/></g>')
    else:
        gait = reach
    nose = c["hoof"] if not rudolph else "#ff2a2a"
    glow = ('<radialGradient id="rudolph"><stop offset="0" stop-color="#ff4d4d" stop-opacity="0.6"/><stop offset="1" stop-color="#ff4d4d" stop-opacity="0"/></radialGradient>'
            '<circle cx="74" cy="12" r="9" fill="url(#rudolph)"/>') if rudolph else ""
    return (
        f'<g transform="translate({x} {y})">{gait}'
        f'<path d="M9 22Q4 19 6 15Q11 17 11.6 21Z" fill="{c["fur_white"]}"/>'  # short white tail
        # body: hump over the shoulders, a deep chest, a tucked belly, a round haunch
        f'<path d="M10 23C10 17 15 14.6 22 15C28 15.4 32 15 38 14C42 12.4 47 12.6 50 15.6C53.6 19.4 54 27 50.4 32C47.6 35.6 42.6 35.8 38.6 34.6C33.6 33.2 27.6 33.6 22.6 35C16.4 36.8 10.4 32.6 10 23Z" fill="{c["fur"]}"/>'
        f'<path d="M22.6 35C27.6 33.6 33.6 33.2 38.6 34.6C42.6 35.8 47.6 35.6 50.4 32C49 35.8 44 37.4 38.6 36.4C33.6 35.2 27.6 35.6 22.6 36.6Z" fill="{c["belly"]}"/>'
        f'<path d="M12 20C14 24 18 27 23 28M38 15C43 19 46 24 46 30M27 16.4C31 17 35 16.6 38 15" stroke="{c["fur_dark"]}" stroke-width="1" fill="none" opacity="0.45"/>'
        # thick neck rising forward, a creamy shaggy mane beneath it
        f'<path d="M42 16C45 8 50 3 55 0L62 4.6C58 10 55 18 52 28Z" fill="{c["fur"]}"/>'
        f'<path d="M52 28C54 22 56 15 60 8.6l1.6 2.6l-2.6 .8l2 2.4l-2.8 .6l1.6 2.6l-3 .4l1.4 2.8l-3 .2l.8 3l-3 -.2z" fill="{c["mane"]}"/>'
        # head: long, a broad pale muzzle, a dark nose, an ear laid back, a bright eye
        f'<path d="M52.6 0.6C55 -4 62 -4.4 66 -1C69 1.4 74.6 5.6 75.4 9.4C75.4 12.6 71.6 14 67.6 13C62.6 11.6 56.6 9 53.6 4.6Z" fill="{c["fur"]}"/>'
        f'<path d="M66.6 10.4C69.6 11.4 73 11.4 75.4 9.6C75.6 12.8 71.4 14.4 67.4 13.4Z" fill="{c["belly"]}"/>'
        f'<path d="M55 -.6C51.6 -3.4 48 -3 48.4 -.6C50.4 1 53 1.6 55.4 1.6Z" fill="{c["fur_dark"]}"/><path d="M54 -.4C52 -1.8 50.4 -1.6 50.2 -.8Z" fill="{c["belly"]}"/>'
        f'<path d="M60.6 2.4h0" stroke="{c["eye"]}" stroke-width="2.6" stroke-linecap="round"/><path d="M61 1.9h0" stroke="#ffffff" stroke-width=".8" stroke-linecap="round"/>'
        f'<path d="M59.4 .8q1.6 -.8 3 .2" stroke="{c["fur_dark"]}" stroke-width=".6" fill="none"/>'
        f'{glow}<path d="M74.2 10.6h0" stroke="{nose}" stroke-width="{4.4 if rudolph else 3.2}" stroke-linecap="round"/>'
        + ('<path d="M73.6 9.8h0" stroke="#ffffff" stroke-width="1" stroke-linecap="round" opacity="0.6"/>' if rudolph else "")
        + f'<path d="M71 13q1.6 .4 3 -.6" stroke="{c["fur_dark"]}" stroke-width=".5" fill="none"/>'
        # antlers: two long beams sweeping back then up and forward, tines on top, a palmate brow tine over the face
        f'<path d="M57.6 -1C55 -7 49 -11 47 -17C46 -21 48 -24 51 -26M50 -12C47 -14 45 -16 44 -19M48 -20L44.6 -23M49.6 -24L47.6 -28M51 -26L54 -28.4'
        f'M60.4 -1C60 -8 62 -13 66 -17C68.6 -20 69 -24 67 -27M63 -12C66 -12 69 -14 71 -16M66.4 -18L70.4 -20M67.6 -22.6L71 -25.6M67 -27L64.6 -30" '
        f'stroke="{c["antler"]}" stroke-width="1.9" stroke-linecap="round" fill="none"/>'
        f'<path d="M58.8 -1.4C60 -4 62.4 -5 64.6 -4.4C64 -3 62.6 -2 60.6 -1.6Z" fill="{c["antler"]}"/>'  # palmate brow tine
        f'<path d="M57.6 -1C55.6 -5.6 51.6 -9.4 49 -14M60.4 -1C60.4 -6 62 -10.6 64.6 -14" stroke="{c["antler_dark"]}" stroke-width=".8" stroke-linecap="round" fill="none"/>'
        # harness: collar with bells, girth strap and saddle pad
        f'<path d="M47.4 15Q43.4 23 47.6 31" stroke="{c["harness"]}" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
        f'<path d="M34.6 15Q33.4 25 35.4 35.4" stroke="{c["harness"]}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
        f'<path d="M46 19Q40 22.6 34.4 23.4" stroke="{c["harness"]}" stroke-width="2" fill="none"/>'
        f'<path d="M27.6 14.2h10.4l-.6 4.2h-9.2z" fill="{c["harness"]}"/><path d="M27.6 14.2h10.4" stroke="{c["gold"]}" stroke-width=".9"/>'
        f'<path d="M45.8 19h0M45.2 23h0M45.8 27h0" stroke="{c["bell"]}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<path d="M46.2 18.6h0M45.6 22.6h0M46.2 26.6h0" stroke="#ffffff" stroke-width="1" stroke-linecap="round" opacity="0.6"/>'
        "</g>"
    )


def sleigh(mode: str, animated: bool = True) -> str:
    """Santa in his sleigh pulled by two reindeer, flying right; about 320 x 110 units."""
    c = dict(SLEIGH_COLORS)
    if mode != "color":  # one-colour silhouette, Rudolph's nose still glows
        c = {k: mode for k in c}
    sparkles = ""
    for i, (sx, sy, r) in enumerate([(-14, 70, 4), (-38, 58, 3), (-60, 76, 3.5), (-84, 62, 2.5), (-104, 72, 2)]):
        star = (f'<path d="M{sx} {sy - r * 2}L{sx + r * 0.5} {sy - r * 0.5}L{sx + r * 2} {sy}L{sx + r * 0.5} {sy + r * 0.5}'
                f'L{sx} {sy + r * 2}L{sx - r * 0.5} {sy + r * 0.5}L{sx - r * 2} {sy}L{sx - r * 0.5} {sy - r * 0.5}Z" '
                f'fill="{c["sparkle"]}" opacity="{1 - i * 0.16:.2f}">')
        sparkles += star + (twinkle(i * 0.25, 1.2, animated) if animated else "") + "</path>"
    reindeer = _reindeer(c, 158, 50, False, animated, 0.35) + _reindeer(c, 232, 38, True, animated, 0)
    return (
        f'<g>{sparkles}</g>'
        f'<path d="M112 50Q170 58 195 70M112 50Q200 50 268 58" stroke="{c["rein"]}" stroke-width="1.3" fill="none"/>'
        + reindeer +
        '<g transform="translate(2 9)">'
        # gift sack behind Santa: lumpy burlap tied at the neck, presents peeking out
        f'<path d="M20 56Q12 34 30 23Q42 17 54 27Q62 40 56 57Z" fill="{c["sack"]}"/>'
        f'<path d="M24 40Q30 46 28 54M40 26Q46 38 44 54M50 32Q54 42 52 54" stroke="{c["sack_dark"]}" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        f'<path d="M27 25Q38 21 50 25" stroke="{c["sack_dark"]}" stroke-width="2.4" fill="none"/><path d="M38 23.4q-4 -6 -8 -3M38 23.4q4 -7 9 -3" stroke="{c["gold"]}" stroke-width="1.2" fill="none"/>'
        f'<rect x="27" y="10" width="13" height="13" rx="1.5" fill="{c["gift1"]}" transform="rotate(-12 33.5 16.5)"/>'
        f'<rect x="32.3" y="9" width="2.4" height="14" fill="{c["ribbon"]}" transform="rotate(-12 33.5 16.5)"/>'
        f'<path d="M31.4 9.4q-4 -4 -1 -5q2 0 3 4M33.4 9q2 -5 5 -3q1 2 -4 3.6" stroke="{c["ribbon"]}" stroke-width="1.2" fill="none" transform="rotate(-12 33.5 16.5)"/>'
        f'<rect x="42" y="15" width="11" height="11" rx="1.5" fill="{c["gift2"]}" transform="rotate(10 47.5 20.5)"/>'
        f'<rect x="46.4" y="14" width="2.2" height="12" fill="{c["ribbon"]}" transform="rotate(10 47.5 20.5)"/>'
        '</g>'
        # Santa: a red coat shaded on his back, white fur down the front and at the cuff, a belt with
        # a gold buckle, rosy face, bushy brows, a curled moustache, a beard streaming in the wind,
        # a floppy hat with a fur band and a bobbing pompom, the reins in a green mitten
        f'<path d="M66 64Q62 40 76 34Q92 30 98 44Q102 56 100 64Z" fill="{c["coat"]}"/>'
        f'<path d="M66 64Q62 44 72 36Q70 50 74 64Z" fill="{c["coat_dark"]}"/>'
        f'<path d="M93 36Q99 46 99 60l-4 1Q95 48 90 38Z" fill="{c["fur_white"]}"/>'
        f'<path d="M66 59H100V65.6H66Z" fill="{c["belt"]}"/><rect x="88.6" y="58.6" width="7.4" height="7.4" rx="1" fill="none" stroke="{c["gold"]}" stroke-width="1.6"/>'
        f'<path d="M94 42Q104 44 111 49.4" stroke="{c["coat"]}" stroke-width="7.4" stroke-linecap="round" fill="none"/>'
        f'<path d="M96 44Q104 46 108 49" stroke="{c["coat_dark"]}" stroke-width="2" stroke-linecap="round" fill="none" opacity="0.6"/>'
        f'<path d="M106 47L109.4 49.6" stroke="{c["fur_white"]}" stroke-width="7.6" stroke-linecap="round"/>'
        f'<path d="M113.4 50.6h0" stroke="{c["mitten"]}" stroke-width="8" stroke-linecap="round"/><path d="M112 48.6q2 -1 3.4 .6" stroke="#ffffff" stroke-width=".8" fill="none" opacity="0.4"/>'
        f'<path d="M80.4 25C79 33 76 40 71 45C75 45.4 78 44.6 80 43.6C80.4 47 82.4 49.4 86 50C87 47 88 45 88.6 43.6C93 44 97 39 97.4 30C93 33 85 31 80.4 25Z" fill="{c["beard"]}"/>'
        f'<path d="M77 41q-2 2 -4 2.6M82 46q0 2 1.6 3M87 44l.4 3M92 40q1 2 0 4" stroke="#d8dce4" stroke-width=".8" fill="none"/>'
        f'<path d="M88 24h0" stroke="{c["skin"]}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M93 26.6h0" stroke="{c["cheek"]}" stroke-width="4.4" stroke-linecap="round" opacity="0.7"/>'
        f'<path d="M95 25.4h0" stroke="{c["nose_pink"]}" stroke-width="4" stroke-linecap="round"/><path d="M95.6 24.6h0" stroke="#ffffff" stroke-width="1" stroke-linecap="round" opacity="0.6"/>'
        f'<path d="M90.8 23.8q.9 -1 1.8 0" stroke="{c["eye"]}" stroke-width="1.1" fill="none" stroke-linecap="round"/>'
        f'<path d="M89.4 22.4q2.4 -1.6 4.8 -.2" stroke="{c["brow"]}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
        f'<path d="M95 27.6C98 27 99.6 29 98.6 31C97.6 29.4 96 29.4 94.6 29.2C93 30 90 31.4 87.6 30.4C86.6 29.6 87 28 88.4 28C90.6 28.6 92.8 27.4 95 27.6Z" fill="{c["beard"]}"/>'
        f'<path d="M93.6 31.6q1 .8 2 0" stroke="{c["coat_dark"]}" stroke-width=".8" fill="none"/>'
        f'<path d="M78.6 18C78.4 12 81 7.4 86 5.6C82 4.4 76 5 72 8.6C69.4 11 68 14 67.4 17.4L70.4 18C71 15 72.6 12.4 75.6 10.8C77.4 13 78 15.4 78.6 18Z" fill="{c["coat_dark"]}"/>'
        f'<path d="M78.6 18C79 10 84 5.6 90.4 5.6C95.6 6 98.6 10.6 98 18Z" fill="{c["coat"]}"/>'
        f'<path d="M86 5.6C82 4.6 76.6 5.6 73 8.8C75.6 8 79 8.2 81.6 9.4C83 7.6 84.4 6.4 86 5.6Z" fill="{c["coat"]}"/>'
        f'<path d="M90 6.4C94 7.4 96.4 11 96.6 16" stroke="#ffffff" stroke-width="1" fill="none" opacity="0.25"/>'
        f'<g><path d="M68.6 18.6h0" stroke="{c["fur_white"]}" stroke-width="7" stroke-linecap="round"/><path d="M67.4 17.4h0" stroke="#ffffff" stroke-width="2" stroke-linecap="round" opacity="0.6"/>'
        + ('<animateTransform attributeName="transform" type="translate" values="0 0;-1.2 1.4;0 0" dur="0.7s" repeatCount="indefinite"/>' if animated else "") + '</g>'
        f'<rect x="77.6" y="16" width="20.4" height="5" rx="2.5" fill="{c["fur_white"]}"/><path d="M80 17.6h3M86 17.4h4M92 17.6h3" stroke="#d8dce4" stroke-width=".7"/>'
        # sleigh: a scrolled wooden body, red lacquer with gold filigree, a padded seat back, a brass
        # lantern on the dash, gold runners curling at the front
        f'<path d="M14 58Q8 58 9 66L14 88Q16 95 25 95H106Q122 95 128 80Q136 60 146 56Q151 54 148 49Q138 47 128 59Q120 69 108 69H46Q44 58 14 58Z" fill="{c["body"]}"/>'
        f'<path d="M16 84H120Q116 95 106 95H25Q17 95 16 88Z" fill="{c["body_dark"]}"/>'
        f'<path d="M12 59Q44 57 47 69H108Q120 69 128 59Q138 47 148 49" stroke="{c["gold"]}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
        f'<path d="M148 49q4 -6 -1 -8q-4 0 -3 4q1 2 3 1" stroke="{c["gold"]}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'  # scroll
        f'<path d="M28 78q6 -8 14 -3q5 4 0 7q-3 1 -4 -2M60 78q6 -8 14 -3q5 4 0 7q-3 1 -4 -2M92 78q6 -8 14 -3q5 4 0 7q-3 1 -4 -2" stroke="{c["gold"]}" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
        f'<path d="M22 88H116" stroke="{c["gold"]}" stroke-width=".9" opacity="0.7"/>'
        f'<path d="M137.6 50.6v-3" stroke="{c["gold"]}" stroke-width="1.2"/>'
        f'<path d="M135.2 47.6h4.8v-6h-4.8z" fill="{c["lantern"]}" stroke="{c["gold"]}" stroke-width=".9"/>'
        f'<path d="M134.6 41.6h6l-1.2 -2h-3.6zM137.6 39.6v-1.6" fill="{c["gold"]}" stroke="{c["gold"]}" stroke-width=".8"/>'
        f'<path d="M137.6 41.6v6" stroke="{c["gold"]}" stroke-width=".5"/>'
        + ('<radialGradient id="lanternglow"><stop offset="0" stop-color="#ffd76a" stop-opacity="0.55"/><stop offset="1" stop-color="#ffd76a" stop-opacity="0"/></radialGradient>'
           '<circle cx="137.6" cy="44.6" r="11" fill="url(#lanternglow)"/>' if mode == "color" else "")
        + f'<path d="M30 95V103M64 95V103M100 95V103" stroke="{c["runner"]}" stroke-width="2.4"/>'
        f'<path d="M4 103H124Q142 103 144 90Q145 82 137 83Q133 85 136 88" stroke="{c["runner"]}" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
        f'<path d="M6 102.2H124" stroke="#ffffff" stroke-width=".8" opacity="0.4"/>'
    )


def sky_svg(s: dict, animated: bool = True) -> str:
    """Sky layer, 1600 x 900: stars, moon, falling snow and Santa's sleigh crossing it."""
    rnd = random.Random(25)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMin slice">']
    if s.get("stars"):
        for k in range(3):
            dots = "".join(
                f'<circle cx="{rnd.randint(0, 1600)}" cy="{rnd.randint(0, 520)}" r="{rnd.choice((1, 1.4, 1.8))}"/>'
                for _ in range(22)
            )
            parts.append(f'<g fill="#ffffff" opacity="0.8">{dots}{twinkle(k * 0.9, 2.8, animated)}</g>')
    if s.get("moon"):
        parts.append(f'<circle cx="1280" cy="170" r="64" fill="{s["moon"]}" opacity="{s["moon_opacity"]}"/>')
        # a soft halo fading out (ha-seasons: a gradient instead of ha-christmas's flat disc)
        parts.append(f'<radialGradient id="moonhalo"><stop offset="0.5" stop-color="{s["moon"]}" stop-opacity="{s["moon_opacity"] * 0.3:.2f}"/>'
                     f'<stop offset="1" stop-color="{s["moon"]}" stop-opacity="0"/></radialGradient>'
                     f'<circle cx="1280" cy="170" r="150" fill="url(#moonhalo)"/>')
    # Falling snow: the same field drawn twice, 900 units apart, slid down in a loop.
    field = "".join(
        f'<circle cx="{rnd.randint(0, 1600)}" cy="{y}" r="{rnd.choice((1.5, 2, 2.5, 3))}"/>'
        for y in (rnd.randint(0, 900) for _ in range(70))
    )
    stroke = f' stroke="{s["snow_stroke"]}" stroke-width="0.8"' if s.get("snow_stroke") else ""
    if animated:
        parts.append(
            f'<g fill="{s["snow"]}" opacity="{s["snow_opacity"]}"{stroke}>'
            '<animateTransform attributeName="transform" type="translate" values="0 -900;0 0" dur="40s" repeatCount="indefinite"/>'
            f'<g>{field}</g><g transform="translate(0 900)">{field}</g></g>'
        )
        # Santa: crosses the sky every 30 s, gently rising and falling.
        parts.append(
            '<g><animateTransform attributeName="transform" type="translate" values="-420 300;1900 240" dur="30s" repeatCount="indefinite"/>'
            '<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -14;0 0" dur="3s" repeatCount="indefinite"/>'
            f'<g transform="scale(1.3)">{sleigh(s["sleigh"])}</g></g></g>'
        )
    else:  # still scene: settled snow field, Santa caught in mid-flight
        parts.append(f'<g fill="{s["snow"]}" opacity="{s["snow_opacity"]}"{stroke}>{field}</g>')
        parts.append(f'<g transform="translate(1010 300) scale(1.3)">{sleigh(s["sleigh"], False)}</g>')
    parts.append("</svg>")
    return "".join(parts)


# The tree is drawn in tenths of a unit (integers keep the paths short) inside a scale(.1) group.
GREENS = {"deep": "#0c3a20", "shade": "#15552d", "mid": "#1f7040", "light": "#3f9a58"}
WHORLS = 15


def _rel(points: list[tuple[float, float]]) -> str:
    """A path through whole-unit points in relative coordinates, the shortest way to write needles."""
    pts = [(round(x), round(y)) for x, y in points]
    d, (px, py) = f"M{pts[0][0]} {pts[0][1]}l", pts[0]
    for x, y in pts[1:]:
        d += f"{x - px} {y - py} "
        px, py = x, y
    return d.rstrip()


def _bough(rnd: random.Random, y: float, length: float, phi: float) -> tuple[str, str, str]:
    """A fir bough leaving the trunk at height y towards phi (0: at the viewer, +-90 degrees: sideways):
    a drooping, pointed frond whose edge is all needles; returns (outline, lit needles, frosted tip)."""
    s, c = math.sin(math.radians(phi)), math.cos(math.radians(phi))
    dx, dy = length * s, length * (0.2 + 0.32 * c)
    qx, qy = dx * 0.55, dy * 0.3 - length * 0.05
    width = 40 + length * (0.085 + 0.04 * c)
    n = max(5, round(math.hypot(dx, dy) / 42))

    def at(u: float, side: float, ahead: float = 0) -> tuple[float, float]:
        x = 2 * (1 - u) * u * qx + u * u * dx
        yy = 2 * (1 - u) * u * qy + u * u * dy - 60 * abs(s) * max(0, u - 0.6)
        tx, ty = (1 - u) * qx + u * (dx - qx), (1 - u) * qy + u * (dy - qy)
        d = math.hypot(tx, ty) or 1
        w = side * width * min(1, 0.5 + u) * (1 - max(0, u - 0.35) / 0.65 * 0.82)
        return 1000 + x - ty / d * w + tx / d * ahead, y + yy + tx / d * w + ty / d * ahead

    left, right, lit, frost = [], [], "", ""
    for i in range(n):
        u = (i + 0.6) / n
        for side, pts in ((-1, left), (1, right)):
            pts.append(at(u - 0.3 / n, side * 0.5))
            pts.append(at(u, side * rnd.uniform(0.9, 1.25), rnd.uniform(26, 40)))
        for side in (-1, 1):
            needle = _rel([at(u - 0.2 / n, side * 0.06), at(u, side * rnd.uniform(0.55, 0.9), 30)])
            if u > 0.78 and side * s <= 0.2:
                frost += needle
            elif i % 2 or side * s < 0:
                lit += needle
    return _rel([(1000.0, y - 10), *left, at(1, 0, 34), *right[::-1]]) + "z", lit, frost


def _boughs() -> str:
    """The fir, whorl by whorl from the foot to the crown: each one a ring of boughs over its own
    shadow, darker on the side away from the light, with lit needles and frosted tips."""
    rnd = random.Random(12)
    out = f'<path d="M1000 260L1400 2400Q1000 2660 600 2400Z" fill="{GREENS["deep"]}"/>'
    for k in range(WHORLS):
        t = k / (WHORLS - 1)
        y, length = 2225 - 1835 * t ** 0.95, 800 * (1 - t) ** 0.95 + 105
        count = 6 + round(7 * (1 - t))
        shade, mid, dim, lit, frost = "", "", "", "", ""
        phis = [-88 + 176 * i / (count - 1) + rnd.uniform(-6, 6) for i in range(count)]
        for phi in sorted(phis, key=abs, reverse=True):
            shape, needles, white = _bough(rnd, y + rnd.uniform(-22, 22), length * rnd.uniform(0.92, 1.08), phi)
            frost += white
            if phi > 30:
                shade, dim = shade + shape, dim + needles
            else:
                mid, lit = mid + shape, lit + needles
        out += (f'<path d="{shade}{mid}" fill="{GREENS["deep"]}" transform="translate(0 42)"/>'
                f'<path d="{shade}" fill="{GREENS["shade"]}"/><path d="{mid}" fill="{GREENS["mid"]}"/>'
                f'<g fill="none" stroke-width="8"><path d="{dim}" stroke="{GREENS["mid"]}"/><path d="{lit}" stroke="{GREENS["light"]}"/>'
                f'<path d="{frost}" stroke="#e6f1f5" opacity="0.75"/></g>')
    # the leader, up into the star
    leader = "".join(_rel([(1000, v), (1000 + sx * (22 + (v - 280) * 0.32), v - 26)]) for v in range(300, 460, 14) for sx in (-1, 1))
    return out + (f'<path d="M1000 240L1040 440H960Z" fill="{GREENS["shade"]}"/>'
                  f'<path d="{leader}" stroke="{GREENS["light"]}" stroke-width="9" stroke-linecap="round"/>')


def _half(y: float) -> float:
    """Half width of the tree at height y, a little inside its silhouette."""
    return max(0, (y - 26) * 0.375)


def _swags() -> list[list[tuple[float, float]]]:
    """The turns of a garland wound around the cone: slanted, sagging in front."""
    turns = []
    for y in (78, 112, 148, 186, 222):
        pts = []
        for i in range(25):
            a = math.pi * (i / 24 - 0.5)
            yy = y - 7 * math.sin(a) + (y * 0.085) * math.cos(a)
            pts.append((100 + _half(yy) * math.sin(a), yy))
        turns.append(pts)
    return turns


def _tinsel(gold: str) -> str:
    """A bushy gold garland: a dark core, bristles all around it and bright glints."""
    rnd = random.Random(5)
    core, hair, glint = "", "", ""
    for pts in _swags():
        core += "M" + "L".join(f"{x * 10:.0f} {y * 10:.0f}" for x, y in pts)
        for (x0, y0), (x1, y1) in pairwise(pts):
            for _ in range(max(2, round(math.hypot(x1 - x0, y1 - y0) / 1.1))):
                u, a, r = rnd.random(), rnd.uniform(0, math.tau), rnd.uniform(22, 42)
                x, y = (x0 + (x1 - x0) * u) * 10, (y0 + (y1 - y0) * u) * 10
                line = f"M{x:.0f} {y:.0f}l{r * math.cos(a):.0f} {r * math.sin(a):.0f}"
                if rnd.random() < 0.22:
                    glint += line
                else:
                    hair += line
    return (f'<path d="{core}" stroke="#8a5a10" stroke-width="34" fill="none" stroke-linecap="round"/>'
            f'<path d="{hair}" stroke="{gold}" stroke-width="7"/><path d="{glint}" stroke="#fff6cf" stroke-width="7"/>')


def _bulbs() -> list[tuple[float, float, int]]:
    """Fairy lights between the turns of tinsel: (x, y, colour index)."""
    out, k = [], 0
    for y, n in ((62, 2), (96, 4), (131, 5), (168, 7), (205, 8), (238, 9)):
        for i in range(n):
            a = math.pi * ((i + 0.5) / n - 0.5) * 0.94
            yy = y + 6 * math.sin(a) + y * 0.07 * math.cos(a)
            x = 100 + _half(yy) * math.sin(a)
            # none over a bauble or behind a present: the lit bulbs are drawn above the whole tree
            if (all(math.hypot(x - bx, yy - by) > r + 5 for bx, by, r, _ in BAUBLES)
                    and not any(gx - 5 < x < gx + w + 5 and yy > gy - 16 for gx, gy, w, *_ in GIFTS)):
                out.append((x, yy, k % 3))
            k += 1
    return out


def _wire() -> str:
    rows: dict[int, list] = {}
    row, last = 0, -1.0
    for x, y, _ in _bulbs():
        if x < last:
            row += 1
        last = x
        rows.setdefault(row, []).append((x, y))
    d = ""
    for pts in rows.values():
        d += f"M{pts[0][0] * 10:.0f} {pts[0][1] * 10 - 30:.0f}"
        for (x0, y0), (x1, y1) in pairwise(pts):
            d += f"Q{(x0 + x1) * 5:.0f} {(y0 + y1) * 5 + 25:.0f} {x1 * 10:.0f} {y1 * 10 - 30:.0f}"
    return f'<path d="{d}" stroke="#08240f" stroke-width="9" fill="none"/>'


def _lights(colors: list[str], lit: bool, animated: bool = False) -> str:
    """The bulbs, unlit (dark glass) or lit: a white-hot heart and the needles around catching the
    colour, rather than a round halo."""
    rnd = random.Random(9)
    out = ""
    for k, col in enumerate(colors):
        glass, heart, rays = "", "", ""
        for x, y, i in _bulbs():
            if i != k:
                continue
            x, y = x * 10, y * 10
            glass += f"M{x:.0f} {y - 40:.0f}q34 26 29 58q-9 28 -29 37q-20 -9 -29 -37q-5 -32 29 -58z"
            heart += f"M{x:.0f} {y + 2:.0f}v20"
            for j in range(9):
                a = math.tau * (j + rnd.uniform(-0.3, 0.3)) / 9
                r = rnd.uniform(78, 104)
                rays += (f"M{x + 46 * math.cos(a):.0f} {y + 50 * math.sin(a):.0f}"
                         f"L{x + r * math.cos(a + 0.12):.0f} {y + r * math.sin(a + 0.12):.0f}")
        if lit:
            out += (f'<g><path d="{rays}" stroke="{col}" stroke-width="13" stroke-linecap="round" opacity="0.55"/>'
                    f'<path d="{glass}" fill="{col}"/><path d="{heart}" stroke="#ffffff" stroke-width="22" stroke-linecap="round" opacity="0.9"/>'
                    f'{twinkle(k * 0.8, 2.4, animated)}</g>')
        else:
            out += f'<path d="{glass}" fill="{col}"/><path d="{glass}" fill="#000000" opacity="0.35"/>'
    return out


# Baubles between the garlands: (x, y, radius, colour index).
BAUBLES = [(94, 73, 5, 0), (112, 92, 5.5, 1), (85, 106, 6, 1), (103, 119, 6, 0), (128, 128, 6, 1), (72, 136, 6.5, 0),
           (96, 155, 7, 1), (122, 163, 7, 0), (60, 172, 7, 1), (148, 174, 6.5, 1), (86, 191, 7.5, 0), (112, 200, 7.5, 1),
           (142, 208, 7.5, 0), (47, 208, 7.5, 0), (66, 229, 8, 1), (100, 236, 8, 0), (164, 226, 7, 1), (131, 240, 8, 1)]
CANES = [(110, 139, 14), (78, 158, -12), (134, 187, 12), (66, 199, -14), (153, 243, 10), (82, 243, -10)]


def _ornaments(t: dict) -> str:
    """Glass baubles hanging under their gold cap, shaded to a dark rim with a window reflection and
    a rim light, and striped candy canes."""
    out = ""
    for x, y, tilt in CANES:
        cane = "M0 13V-3a4 4 0 0 1 8 0v1.6"
        out += (f'<g transform="translate({x} {y}) rotate({tilt})" fill="none"><path d="{cane}" stroke="#7d1020" stroke-width="4" stroke-linecap="round"/>'
                f'<path d="{cane}" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>'
                f'<path d="{cane}" stroke="#d3152f" stroke-width="3" stroke-dasharray="2 2.2"/></g>')
    for x, y, r, i in BAUBLES:
        out += (f'<circle cx="{x + 1}" cy="{y + 2.4}" r="{r}" fill="#04190c" opacity="0.45"/>'
                f'<path d="M{x} {y - r - 5}v3" stroke="#e8d08a" stroke-width=".7"/><path d="M{x - 1.7} {y - r - 2.2}h3.4v3h-3.4z" fill="#d9a93a"/>'
                f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t["balls"][i]}"/><circle cx="{x}" cy="{y}" r="{r}" fill="url(#ball)"/>'
                f'<path d="M{x - r * .6:.1f} {y - r * .1:.1f}q{r * .05:.1f} {-r * .5:.1f} {r * .5:.1f} {-r * .58:.1f}l{r * .12:.1f} {r * .34:.1f}q{-r * .3:.1f} {r * .08:.1f} {-r * .34:.1f} {r * .34:.1f}z" fill="#ffffff" opacity="0.75"/>'
                f'<path d="M{x + r * .1:.1f} {y + r * .8:.1f}q{r * .6:.1f} {-r * .1:.1f} {r * .7:.1f} {-r * .8:.1f}" stroke="#ffffff" stroke-width=".8" fill="none" stroke-linecap="round" opacity="0.4"/>')
    return out


# Presents under the tree: (x, y, width, height, paper, ribbon, pattern), back row first; y is the
# front top edge, the lid is seen from slightly above.
GIFTS = [(30, 260, 36, 31, "#2f8f5b", "#f2c14e", "dots"), (134, 257, 38, 34, "#c8102e", "#f2c14e", "stripes"),
         (108, 266, 27, 27, "#e9b949", "#c8102e", "dots"), (62, 270, 30, 24, "#2b6fd6", "#ffffff", "stripes"),
         (90, 280, 27, 16, "#7d3fb0", "#f2c14e", "dots"), (10, 279, 25, 16, "#c8102e", "#ffffff", "stripes"),
         (160, 281, 26, 15, "#1f7f86", "#ffffff", "dots")]


def _gifts(snow: str) -> str:
    """Wrapped presents standing in the snow: a lit lid, a front in patterned paper, a shaded side,
    satin ribbon crossing over the lid and a looped bow."""
    out = ('<radialGradient id="under"><stop offset="0" stop-color="#1b2b55" stop-opacity="0.5"/>'
           '<stop offset="1" stop-color="#1b2b55" stop-opacity="0"/></radialGradient>'
           '<ellipse cx="100" cy="290" rx="100" ry="10" fill="url(#under)"/>')
    for x, y, w, h, box, rib, pattern in GIFTS:
        d, side = 5, 6  # depth of the lid, width of the side
        f = w - side
        cx, top = x + f / 2, y - d
        if pattern == "dots":
            deco = "".join(f"M{x + 3.5 + i * 5 + (j % 2) * 2.5:g} {y + 4 + j * 4.6:g}h0"
                           for j in range(int((h - 3) / 4.6)) for i in range(int((f - 5) / 5) + 1))
            paint = 'stroke-width="1.5" stroke-linecap="round"'
        else:
            deco = "".join(f"M{x + i:g} {y}v{h}" for i in range(3, int(f), 5))
            paint = 'stroke-width="1.3"'
        out += (f'<path d="M{x} {y}h{f}v{h}h{-f}z" fill="{box}"/><path d="{deco}" stroke="#ffffff" {paint} opacity="0.35"/>'
                f'<path d="M{x + f} {y}l{side} {-d}v{h - 1}l{-side} {d + 1}z" fill="{box}"/><path d="M{x + f} {y}l{side} {-d}v{h - 1}l{-side} {d + 1}z" fill="#000000" opacity="0.32"/>'
                f'<path d="M{x} {y}l{side} {-d}h{f}l{-side} {d}z" fill="{box}"/><path d="M{x} {y}l{side} {-d}h{f}l{-side} {d}z" fill="#ffffff" opacity="0.22"/>'
                f'<path d="M{cx - 2:g} {y + h}v{-h}l{side} {-d}h4l{-side} {d}v{h}z" fill="{rib}"/>'
                f'<path d="M{x} {y + h * .5:g}h{f}l{side} {-d}v3.4l{-side} {d}h{-f}z" fill="{rib}"/>'
                f'<path d="M{cx + 1.2:g} {y}v{h}" stroke="#000000" stroke-width="1" opacity="0.14"/>'
                f'<path d="M{x} {y + h - 1.5:g}h{f}v1.5h{-f}z" fill="#000000" opacity="0.16"/>')
        bx, by = cx + side / 2, top + d / 2
        out += (f'<path d="M{bx:g} {by:g}c-3 -9 -13 -8 -11 -2c1 3 7 3 11 2c4 1 10 1 11 -2c2 -6 -8 -7 -11 2z" fill="{rib}"/>'
                f'<path d="M{bx:g} {by:g}c-2 -4 -8 -5 -8 -2c1 2 5 2 8 2c3 0 7 0 8 -2c0 -3 -6 -2 -8 2z" fill="#000000" opacity="0.2"/>'
                f'<path d="M{bx:g} {by:g}l-6 6M{bx:g} {by:g}l5 6.4" stroke="{rib}" stroke-width="2" stroke-linecap="round"/>'
                f'<circle cx="{bx:g}" cy="{by:g}" r="2" fill="{rib}"/>')
    # drifts of snow against the foot of the presents
    return out + ('<path d="M2 297Q12 290 24 294Q40 289 58 294Q74 290 90 295Q112 291 130 294Q150 288 166 294Q184 290 198 297Q150 301 100 300Q40 301 2 297Z" fill="' + snow + '"/>'
                  '<path d="M8 297.6Q60 294.6 100 297.6T192 297.4" stroke="#b9c8e6" stroke-width="1" fill="none" opacity="0.7"/>')


def tree_svg(t: dict, animated: bool = True, part: str = "all") -> str:
    """Decorated Christmas tree, 200 x 300 units: a fir drawn bough by bough, tinsel, fairy lights,
    glass baubles, candy canes, a faceted star and presents in the snow. `part`: "base" (the still
    tree, bulbs unlit), "motion" (lit bulbs and sparkles, twinkling) or "all" (still, everything)."""
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 300">']
    if part != "motion":
        p.append('<radialGradient id="ball" cx="0.36" cy="0.3" r="0.78"><stop offset="0" stop-color="#ffffff" stop-opacity="0.5"/>'
                 '<stop offset="0.35" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.7" stop-color="#000000" stop-opacity="0.12"/>'
                 '<stop offset="1" stop-color="#000000" stop-opacity="0.5"/></radialGradient>'
                 f'<path d="M91 236h18l3 58h-24z" fill="{t["trunk"]}"/><path d="M102 236h7l3 58h-9zM94 250l-1 40M98 256v34" fill="#000000" stroke="#000000" stroke-width=".8" opacity="0.3"/>'
                 f'<g transform="scale(.1)">{_boughs()}{_tinsel(t["garland"])}{_wire()}{_lights(t["lights"], False)}</g>{_ornaments(t)}')
    if part != "base":
        p.append(f'<g transform="scale(.1)">{_lights(t["lights"], True, animated)}</g>')
    # faceted star with twinkling sparkles around it: light and dark facets, thin golden rim
    pts = [(100, 0), (105.3, 11.7), (118, 13), (108.5, 21.6), (111.2, 34),
           (100, 27.6), (88.8, 34), (91.5, 21.6), (82, 13), (94.7, 11.7)]
    star = "M" + "L".join(f"{x} {y}" for x, y in pts) + "Z"
    light = "".join(f"M100 18L{pts[k][0]} {pts[k][1]}L{pts[k + 1][0]} {pts[k + 1][1]}Z" for k in range(0, 10, 2))
    dark = "".join(f"M100 18L{pts[k][0]} {pts[k][1]}L{pts[(k + 1) % 10][0]} {pts[(k + 1) % 10][1]}Z" for k in range(1, 10, 2))
    sparkles = ""
    for i, (x, y, r, op) in enumerate([(80, 5, 5, 0.9), (121, 6, 4, 0.8), (118, 30, 3, 0.7), (83, 28, 2.6, 0.6)]):
        w = r * 0.22
        sparkles += (f'<path d="M{x} {y - r}Q{x + w:.1f} {y - w:.1f} {x + r} {y}Q{x + w:.1f} {y + w:.1f} {x} {y + r}'
                     f'Q{x - w:.1f} {y + w:.1f} {x - r} {y}Q{x - w:.1f} {y - w:.1f} {x} {y - r}Z" fill="{t["star"]}" opacity="{op}">'
                     f'{twinkle(i * 0.6, 2.4, animated)}</path>')
    if part != "base":
        p.append(sparkles)
    if part != "motion":
        p.append(f'<path d="{star}" fill="{t["star"]}"/><path d="{light}" fill="#ffffff" opacity="0.35"/>'
                 f'<path d="{dark}" fill="#b07a00" opacity="0.3"/>'
                 f'<path d="{star}" fill="none" stroke="#a86f00" stroke-width="0.8" stroke-linejoin="round"/>')
    if part != "motion":
        p.append(_gifts(t["drift"]))
    p.append("</svg>")
    return "".join(p)


def _crest(kind: str, x: float) -> float:
    """Height of the snow at x: the wooded far ridge, the middle hill, the near field."""
    if kind == "far":
        return 62 + 15 * math.sin(x / 190 + 0.6) + 7 * math.sin(x / 71)
    if kind == "mid":
        return 100 - 24 * math.sin(x / 255 - 0.35) - 6 * math.sin(x / 97 + 1)
    return 158 - 11 * math.sin(x / 330 + 0.5) - 4 * math.sin(x / 120)


def _slope(kind: str, close: bool = True) -> str:
    pts = [(x, _crest(kind, x)) for x in range(-40, 1681, 40)]
    d = f"M{pts[0][0]} {pts[0][1]:.0f}"
    for (x0, y0), (x1, y1) in pairwise(pts):
        d += f"Q{x0} {y0:.1f} {(x0 + x1) / 2:g} {(y0 + y1) / 2:.1f}"
    return d + (f"L1640 {GROUND_BOTTOM}H-40Z" if close else "")


GROUND_TOP, GROUND_BOTTOM = -60, 220


def _far_wood(rnd: random.Random) -> str:
    """The fir wood on the far ridge, one jagged silhouette thinning out in clearings."""
    d, x = "", -10.0
    while x < 1610:
        density = min(1, (math.sin(x / 130 + 2) + 0.8) * 1.3)  # the firs get smaller towards a clearing
        if density > 0.1:
            h, w = rnd.uniform(17, 38) * (0.35 + 0.65 * density), rnd.uniform(5.5, 8.5) * (0.5 + 0.5 * density)
            y = _crest("far", x) + 4
            d += (f"M{x:.0f} {y - h:.0f}l{w * .5:.1f} {h * .36:.1f}h{-w * .2:.1f}l{w * .4:.1f} {h * .3:.1f}h{-w * .2:.1f}l{w * .5:.1f} {h * .34:.1f}"
                  f"h{-w * 2:.1f}l{w * .5:.1f} {-h * .34:.1f}h{-w * .2:.1f}l{w * .4:.1f} {-h * .3:.1f}h{-w * .2:.1f}z")
        x += rnd.uniform(6, 14)
    return d


def _snowy_firs(rnd: random.Random) -> tuple[str, str, str]:
    """Firs loaded with snow on the middle hill: (boughs, snow lying on them, shadows on the slope)."""
    boughs, snow, shadows = "", "", ""
    for x, h in ((62, 78), (104, 56), (142, 88), (196, 50), (402, 46), (436, 66), (478, 42), (742, 60), (784, 84),
                 (822, 52), (1010, 44), (1046, 62), (1236, 54), (1530, 70), (1572, 92)):
        y = _crest("mid", x) + 7
        shadows += f"M{x - 5} {y:.0f}q{h * .5:.0f} {h * .04:.0f} {h * .95:.0f} {h * .3:.0f}q{-h * .55:.0f} {-h * .06:.0f} {-h * .95 + 8:.0f} {-h * .24:.0f}z"
        boughs += f"M{x - 2} {y - 8:.0f}h4v9h-4z"
        for k in range(5, -1, -1):  # from the foot up
            top, w = y - h + h * 0.135 * k, h * (0.075 + 0.05 * k)
            low = top + h * 0.25
            boughs += f"M{x} {top:.1f}"
            for i in range(7):  # the ragged edge, right to left
                u = 1 - i / 3
                boughs += f"L{x + w * u:.1f} {low + (2.4 if i % 2 else 0) - abs(u) * 1.5 + rnd.uniform(-.7, .7):.1f}"
            boughs += "z"
            # the snow lies on the upper side, hanging in lobes over the edge
            snow += (f"M{x} {top:.1f}L{x - w * .92:.1f} {low - 2.6:.1f}q{w * .22:.1f} 2 {w * .42:.1f} {-h * .035:.1f}q{w * .2:.1f} {h * .05:.1f} {w * .5:.1f} {-h * .03:.1f}"
                     f"q{w * .2:.1f} {h * .03:.1f} {w * .5:.1f} {-h * .01:.1f}z")
    return boughs, snow, shadows


# Wind-blown drifts of the near field: (x, y, width, height).
DRIFTS = [(-60, 186, 330, 17), (180, 204, 380, 15), (420, 180, 300, 12), (640, 207, 420, 17), (800, 184, 280, 11),
          (1010, 198, 330, 15), (1220, 184, 300, 12), (1330, 209, 330, 14)]


def _prints() -> str:
    """Boot prints crossing the field towards the presents, larger as they come nearer."""
    d = ""
    for i in range(30):
        u = i / 29
        x, y = 470 + 720 * u, 166 + 40 * u ** 1.3 + 4 * math.sin(u * 7)
        r = 3 + 2.4 * u
        y += r * 0.75 * (1 if i % 2 else -1)
        d += f"M{x:.0f} {y:.1f}a{r:.1f} {r * .42:.1f} 0 1 0 {r * 2:.1f} 0a{r:.1f} {r * .42:.1f} 0 1 0 {-r * 2:.1f} 0z"
    return d


def ground_svg(g: dict) -> str:
    """Snowy country, 1600 x 280 units: a misty fir wood on the far ridge, a hill with firs loaded with
    snow, and a near field of wind-blown drifts, blue in their hollows, crossed by boot prints."""
    rnd = random.Random(4)
    boughs, snow, shadows = _snowy_firs(rnd)

    def fade(name: str, top: str, bottom: str) -> str:
        return (f'<linearGradient id="{name}" x2="0" y2="1"><stop stop-color="{top}"/>'
                f'<stop offset="1" stop-color="{bottom}"/></linearGradient>')

    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {GROUND_TOP} 1600 {GROUND_BOTTOM - GROUND_TOP}">',
         fade("far", g["far"], g["back"]), fade("mid", g["back"], g["shade"]), fade("near", g["front"], g["back"]),
         *(f'<radialGradient id="{name}"><stop offset="0.25" stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
           for name, c, o in (("lit", g["front"], 1), ("lee", g["shade"], 0.9))),
         f'<path d="{_far_wood(rnd)}" fill="{g["wood"]}"/><path d="{_slope("far")}" fill="url(#far)"/>',
         f'<path d="{_slope("mid")}" fill="url(#mid)"/><path d="{_slope("mid", False)}" stroke="{g["front"]}" stroke-width="2" fill="none" opacity="0.5"/>',
         f'<path d="{shadows}" fill="{g["hollow"]}" opacity="0.5"/><path d="{boughs}" fill="{g["fir"]}"/><path d="{snow}" fill="{g["front"]}"/>',
         f'<path d="{_slope("near")}" fill="url(#near)"/>']
    for x, y, w, h in DRIFTS:  # a soft hollow in the lee of each drift, then its rounded, lit back
        p.append(f'<ellipse cx="{x + w * .62:.0f}" cy="{y + h * .7:.0f}" rx="{w * .6:.0f}" ry="{h * 1.1:.0f}" fill="url(#lee)"/>'
                 f'<ellipse cx="{x + w * .45:.0f}" cy="{y - h * .25:.0f}" rx="{w * .55:.0f}" ry="{h * .85:.0f}" fill="url(#lit)"/>')
    ripples = "".join(f"M{x} {_crest('near', x) + dy:.0f}q{w / 2:g} {-rnd.randint(2, 5)} {w} 1" for x, dy, w in
                      ((rnd.randint(0, 1540), rnd.randint(8, 50), rnd.randint(26, 80)) for _ in range(30)))
    glints = "".join(f"M{x} {_crest('near', x) + rnd.randint(5, 55):.0f}h0" for x in (rnd.randint(0, 1600) for _ in range(110)))
    p.append(f'<path d="{ripples}" stroke="{g["shade"]}" stroke-width="1.2" stroke-linecap="round" fill="none" opacity="0.7"/>'
             f'<path d="{_prints()}" fill="{g["front"]}" transform="translate(1 1.6)"/><path d="{_prints()}" fill="{g["hollow"]}"/>'
             f'<path d="{glints}" stroke="#ffffff" stroke-width="1.6" stroke-linecap="round"/></svg>')
    return "".join(p)


def data_uri(svg: str) -> str:
    """SVG as a compact data URI: single-quoted attributes, only the characters that must be
    escaped are (`<`, `>`, `#`, `%`…)."""
    return "data:image/svg+xml," + quote(svg.replace('"', "'"), safe=" ='\":/;,()-._~!*")


def layers(mode: str, animated: bool = True) -> list[str]:
    """The scenery layers of ha-panel-background (tree, snowy ground, sky), sized as in
    ha-christmas: viewport units measured from the top, so they stay put behind every page.
    Animated, the twinkling lights are a layer of their own over the still tree: the browser redraws
    only them."""
    v = STARRY_NIGHT[mode]
    tree, ground = "min(46vh, 440px)", "17.5vw"
    return [
        *(f'right 4vw top calc(98vh - {tree}) / auto {tree} no-repeat fixed url("{data_uri(tree_svg(v["tree"], animated, part))}")'
          for part in (("motion", "base") if animated else ("all",))),
        f'left top calc(100vh - {ground}) / 100vw auto no-repeat fixed url("{data_uri(ground_svg(v["ground"]))}")',
        f'center top / max(100vw, 177.78vh) auto no-repeat fixed url("{data_uri(sky_svg(v["sky"], animated))}")',
    ]
