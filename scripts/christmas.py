"""Christmas scenery: the « Starry Night » look of ha-christmas — Santa's sleigh crossing the sky,
the decorated tree with twinkling lights, falling snow and snowy hills.

Copied from juju35/ha-christmas (scripts/build_themes.py) on purpose: ha-* repositories stay
independent, with no code shared between them. Keep it in step by hand when ha-christmas changes.
"""

from __future__ import annotations

import math
import random
from urllib.parse import quote

# Christmas Starry Night, as in ha-christmas.
STARRY_NIGHT = {
    "light": {
        "sky": {"stars": False, "moon": "#ffffff", "moon_opacity": 0.6, "snow": "#ffffff",
                "snow_opacity": 0.9, "sleigh": "color"},
        "tree": {"needles": "#1f7a3e", "shade": "#17602f", "trunk": "#6b3f1f",
                 "garland": "#e9b949", "lights": ["#ffc61a", "#e8344a", "#2b8ae6"],
                 "balls": ["#c8102e", "#e0a526"], "star": "#f2b51d", "snow": False,
                 "gifts": True},
        "ground": {"back": "#f1f5fc", "front": "#ffffff", "fence": False},
    },
    "dark": {
        "sky": {"stars": True, "moon": "#fdf3c6", "moon_opacity": 1, "snow": "#ffffff",
                "snow_opacity": 0.6, "sleigh": "color"},
        "tree": {"needles": "#1f7a3e", "shade": "#17602f", "trunk": "#6b3f1f",
                 "garland": "#f6d36b", "lights": ["#ffd34d", "#ff5a5a", "#7dd3fc"],
                 "balls": ["#d62839", "#e9b949"], "star": "#ffd34d", "snow": False,
                 "gifts": True},
        "ground": {"back": "#aebbd8", "front": "#d4dcee", "fence": False},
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


def _tier(cx: float, top: float, bottom: float, w: float, scallops: int) -> tuple[str, str]:
    """A tier of fir boughs: sides sagging under their weight, the tips drooping at both ends and a
    ragged lower edge of needle tufts; returns (outline, lower edge) paths."""
    r = random.Random(int(top * 7 + w))
    h = bottom - top
    left = (f"M{cx} {top}C{cx - w * 0.25:.1f} {top + h * 0.5:.1f} {cx - w * 0.7:.1f} {bottom - h * 0.12:.1f} {cx - w * 1.04:.1f} {bottom + 3:.1f}")
    teeth = scallops * 4
    step = 2.08 * w / teeth
    edge = ""
    for i in range(teeth):
        x0 = cx - w * 1.04 + step * i
        sag = 6 * math.sin(math.pi * (i + .5) / teeth)  # the middle of the edge hangs lower
        edge += f"L{x0 + step * .5:.1f} {bottom + sag + r.uniform(3, 8):.1f}L{x0 + step:.1f} {bottom + sag * .6 + r.uniform(-1, 2):.1f}"
    right = f"C{cx + w * 0.7:.1f} {bottom - h * 0.12:.1f} {cx + w * 0.25:.1f} {top + h * 0.5:.1f} {cx} {top}Z"
    return left + edge + right, f"M{cx - w * 1.04:.1f} {bottom + 3:.1f}" + edge


# Presents under the tree: (x, y, width, height, box, ribbon), back row first.
GIFTS = [(26, 262, 38, 34, "#2f8f5b", "#f2c14e"), (136, 258, 40, 38, "#c8102e", "#f2c14e"),
         (60, 272, 30, 24, "#2b6fd6", "#ffffff"), (110, 270, 32, 26, "#e9b949", "#c8102e"),
         (88, 280, 26, 16, "#8e3fbf", "#f2c14e"), (6, 280, 22, 16, "#c8102e", "#ffffff")]


def _gifts() -> str:
    """Wrapped presents: shaded side, lid, crossed ribbon and a bow on top."""
    out = ""
    for x, y, w, h, box, rib in GIFTS:
        cx, lid = x + w / 2, min(7, h * 0.28)
        out += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{box}"/>'
                f'<rect x="{x + w * 0.72:.1f}" y="{y}" width="{w * 0.28:.1f}" height="{h}" fill="#000000" opacity="0.15"/>'
                f'<rect x="{x - 2}" y="{y}" width="{w + 4}" height="{lid:.1f}" rx="1.5" fill="{box}"/>'
                f'<rect x="{x - 2}" y="{y + lid - 1.5:.1f}" width="{w + 4}" height="1.5" fill="#000000" opacity="0.2"/>'
                f'<rect x="{cx - 2.5:.1f}" y="{y}" width="5" height="{h}" fill="{rib}"/>'
                f'<rect x="{x}" y="{y + h * 0.58:.1f}" width="{w}" height="4" fill="{rib}"/>'
                f'<path d="M{cx:.1f} {y}C{cx - 11:.1f} {y - 12} {cx - 13:.1f} {y - 1} {cx:.1f} {y}C{cx + 13:.1f} {y - 1} {cx + 11:.1f} {y - 12} {cx:.1f} {y}Z" fill="{rib}"/>'
                f'<path d="M{cx:.1f} {y}L{cx - 5:.1f} {y + 7}M{cx:.1f} {y}L{cx + 5:.1f} {y + 7}" stroke="{rib}" stroke-width="2.4" stroke-linecap="round"/>'
                f'<circle cx="{cx:.1f}" cy="{y - 0.5}" r="2.4" fill="{rib}"/>')
    return out


def tree_svg(t: dict, animated: bool = True) -> str:
    """Decorated Christmas tree, 200 x 300 units: four soft tiers, tinsel garlands with glowing
    bulbs, shiny baubles, a glowing star, and a wooden tub (or presents)."""
    op = t.get("needles_opacity", 1)
    outline = f' stroke="{t["outline"]}" stroke-width="1.6"' if t.get("outline") else ""
    tiers = [(186, 256, 98, 7), (148, 222, 86, 6), (112, 186, 72, 6), (80, 150, 58, 5), (52, 116, 44, 4), (26, 82, 30, 3)]
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 300"><defs>'
         + "".join(f'<radialGradient id="bulb{i}"><stop offset="0" stop-color="{c}" stop-opacity="0.6"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                   for i, c in enumerate(t["lights"]))
         + '<radialGradient id="ball" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="#ffffff" stop-opacity="0.55"/>'
           '<stop offset="0.35" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#000000" stop-opacity="0.35"/></radialGradient></defs>']
    # trunk and tub
    p.append(f'<rect x="90" y="250" width="20" height="24" fill="{t["trunk"]}"/>')
    if not t.get("gifts"):
        p.append(f'<path d="M70 268H130L124 296H76Z" fill="{t["trunk"]}"/>'
                 f'<path d="M71 274H129M73 286H127" stroke="{t["garland"]}" stroke-width="2.4"/>')
    for top, bottom, w, n in tiers:
        body, edge = _tier(100, top, bottom, w, n)
        p.append(f'<path d="{body}" fill="{t["needles"]}" fill-opacity="{op}"{outline}/>')
        if t.get("shade"):
            h = bottom - top
            # the side away from the light in shade, the boughs' undersides darker, needle strokes
            p.append(f'<path d="M100 {top}C{100 + w * 0.25:.1f} {top + h * 0.5:.1f} {100 + w * 0.7:.1f} {bottom - h * 0.12:.1f} {100 + w * 1.04:.1f} {bottom + 3:.1f}'
                     f'L{100 + w * 0.5:.1f} {bottom + 8:.1f}L{100 + w * 0.1:.1f} {bottom + 6:.1f}Q{100 + w * 0.2:.1f} {top + h * 0.5:.1f} 100 {top}Z" fill="{t["shade"]}"/>')
            p.append(f'<path d="M{100 - w * 0.9:.1f} {bottom + 2:.1f}Q100 {bottom - h * 0.25:.1f} {100 + w * 0.9:.1f} {bottom + 2:.1f}" stroke="{t["shade"]}" stroke-width="{h * 0.16:.1f}" fill="none" opacity="0.5"/>')
            rr = random.Random(top)
            hi = "".join(f"M{100 - w * u:.1f} {top + h * (0.3 + u * 0.55) + rr.uniform(-3, 3):.1f}l{-rr.uniform(4, 8):.1f} {rr.uniform(2, 4):.1f}"
                         for u in [k / 7 for k in range(1, 8)])
            p.append(f'<path d="{hi}" stroke="#ffffff" stroke-width="1.2" stroke-linecap="round" opacity="0.18"/>')
        if t.get("snow"):
            p.append(f'<path d="{edge}" stroke="#ffffff" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
    # tinsel garlands with bulbs
    lights, groups = t["lights"], ["", "", ""]
    for k, (top, bottom, w, _) in enumerate(tiers[::-1]):
        y0, x0, x1 = top + (bottom - top) * 0.62, 100 - w * 0.62, 100 + w * 0.62
        y1, ctrl = y0 + 8, y0 + 24
        p.append(f'<path d="M{x0:.1f} {y0:.1f}Q100 {ctrl:.1f} {x1:.1f} {y1:.1f}" stroke="{t["garland"]}" stroke-width="2" fill="none" stroke-dasharray="1 2.4" stroke-linecap="round"/>')
        count = 4 + k
        for i in range(count):
            u = (i + 0.5) / count
            bx = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * 100 + u * u * x1
            by = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * ctrl + u * u * y1
            col = lights[(i + k) % len(lights)]
            groups[(i + k) % 3] += (f'<circle cx="{bx:.1f}" cy="{by + 3:.1f}" r="8" fill="url(#bulb{lights.index(col)})"/>'
                                    f'<circle cx="{bx:.1f}" cy="{by + 3:.1f}" r="3.2" fill="{col}"/><circle cx="{bx - 1:.1f}" cy="{by + 2:.1f}" r="1" fill="#ffffff" opacity="0.7"/>')
    for k, g in enumerate(groups):
        p.append(f"<g>{g}{twinkle(k * 0.5, 1.6, animated)}</g>")
    # baubles with a highlight
    balls = t["balls"]
    for i, (x, y, r) in enumerate([(84, 80, 6), (114, 128, 7.5), (78, 176, 7.5), (126, 186, 6.5), (98, 232, 8), (60, 238, 7), (142, 240, 7), (104, 160, 5.5)]):
        p.append(f'<rect x="{x - 2}" y="{y - r - 3}" width="4" height="3" fill="{t["garland"]}"/>'
                 f'<circle cx="{x}" cy="{y}" r="{r}" fill="{balls[i % len(balls)]}"/><circle cx="{x}" cy="{y}" r="{r}" fill="url(#ball)"/>'
                 f'<circle cx="{x - r * 0.38:.1f}" cy="{y - r * 0.38:.1f}" r="{r * 0.2:.1f}" fill="#ffffff" opacity="0.85"/>')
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
    p.append(sparkles +
             f'<path d="{star}" fill="{t["star"]}"/><path d="{light}" fill="#ffffff" opacity="0.35"/>'
             f'<path d="{dark}" fill="#b07a00" opacity="0.3"/>'
             f'<path d="{star}" fill="none" stroke="#a86f00" stroke-width="0.8" stroke-linejoin="round"/>')
    if t.get("gifts"):
        p.append(_gifts())
    p.append("</svg>")
    return "".join(p)


def ground_svg(g: dict, animated: bool = True) -> str:
    """Snowy hills, 1600 x 220 units; the Chalet adds a chalet and a fence strung with lights."""
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 220">',
         f'<path d="M0 110Q260 40 560 96T1100 84T1600 72V220H0Z" fill="{g["back"]}"/>']
    if g.get("chalet"):
        c = g["chalet"]
        p.append(
            '<g transform="translate(120 34)">'
            f'<rect x="20" y="58" width="120" height="58" fill="{c["wall"]}"/>'
            f'<path d="M4 62L80 8L156 62Z" fill="{c["roof"]}"/>'
            '<path d="M2 62L80 6L158 62" stroke="#ffffff" stroke-width="7" fill="none" stroke-linejoin="round"/>'
            f'<rect x="38" y="72" width="22" height="18" fill="{c["window"]}"/><rect x="100" y="72" width="22" height="18" fill="{c["window"]}"/>'
            '<rect x="70" y="80" width="18" height="36" fill="#4a2a18"/><rect x="118" y="14" width="12" height="24" fill="#6b3420"/></g>'
        )
    if g.get("fence"):
        posts = "".join(f'<rect x="{x}" y="96" width="8" height="44" rx="2"/>' for x in range(330, 760, 70))
        p.append(f'<g fill="{g["wood"]}">{posts}</g>')
        wire = "".join(f"Q{x + 35} 128 {x + 70} 102" for x in range(334, 734, 70))
        p.append(f'<path d="M334 102{wire}" stroke="#2b3a2e" stroke-width="2" fill="none"/>')
        bulbs = [(x + 35, 116) for x in range(334, 734, 70)] + [(x + 18, 110) for x in range(334, 734, 70)] + [(x + 52, 110) for x in range(334, 734, 70)]
        for k in range(3):
            dots = "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{g["bulbs"][(k + i) % 3]}"/>' for i, (x, y) in enumerate(bulbs[k::3]))
            p.append(f"<g>{dots}{twinkle(k * 0.45, 1.4, animated)}</g>")
    p.append(f'<path d="M0 160Q380 110 820 150T1600 140V220H0Z" fill="{g["front"]}"/>')
    p.append("</svg>")
    return "".join(p)


def data_uri(svg: str) -> str:
    """SVG as a compact data URI: single-quoted attributes, only the characters that must be
    escaped are (`<`, `>`, `#`, `%`…)."""
    return "data:image/svg+xml," + quote(svg.replace('"', "'"), safe=" ='\":/;,()-._~!*")


def layers(mode: str, animated: bool = True) -> list[str]:
    """The three scenery layers of ha-panel-background (tree, snowy ground, sky), sized as in
    ha-christmas: viewport units measured from the top, so they stay put behind every page."""
    v = STARRY_NIGHT[mode]
    tree, ground = "min(46vh, 440px)", "13.75vw"
    return [
        f'right 4vw top calc(98vh - {tree}) / auto {tree} no-repeat fixed url("{data_uri(tree_svg(v["tree"], animated))}")',
        f'left top calc(100vh - {ground}) / 100vw auto no-repeat fixed url("{data_uri(ground_svg(v["ground"], animated))}")',
        f'center top / max(100vw, 177.78vh) auto no-repeat fixed url("{data_uri(sky_svg(v["sky"], animated))}")',
    ]
