"""Christmas scenery: the « Starry Night » look of ha-christmas — Santa's sleigh crossing the sky,
the decorated tree with twinkling lights, falling snow and snowy hills.

Copied from juju35/ha-christmas (scripts/build_themes.py) on purpose: ha-* repositories stay
independent, with no code shared between them. Keep it in step by hand when ha-christmas changes.
Drawn finer here than there: the moon (`lunar()` of props.py) and the snow on the firs.
"""

from __future__ import annotations

import math
import random
from itertools import pairwise

from props import lunar

# Christmas Starry Night, as in ha-christmas.
STARRY_NIGHT = {
    "light": {
        "sky": {"stars": False, "moon": "#ffffff", "seas": "#aebfde", "moon_opacity": 0.75, "snow": "#ffffff",
                "snow_opacity": 0.9},
        "tree": {"trunk": "#6b3f1f",
                 "garland": "#e9b949", "lights": ["#ffc61a", "#e8344a", "#2b8ae6"],
                 "balls": ["#c8102e", "#e0a526"], "star": "#f2b51d", "drift": "#ffffff"},
        "ground": {"far": "#d9e4f5", "back": "#eaf0fb", "front": "#ffffff", "shade": "#c3d2ec",
                   "hollow": "#9fb5dc", "wood": "#93abc9", "fir": "#2f5d4c"},
    },
    "dark": {
        "sky": {"stars": True, "moon": "#fdf3c6", "seas": "#a89c86", "moon_opacity": 1, "snow": "#ffffff",
                "snow_opacity": 0.6},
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


# The reindeer: coat from the back to the belly, ruff, antlers, harness.
REINDEER = {"top": "#a8754a", "fur": "#875433", "low": "#5c3720", "leg": "#6f4429", "leg_far": "#4c2d1a", "cream": "#ead9bd",
        "cream_low": "#c9b08a", "antler": "#c9a46c", "antler_dark": "#8a6a3e", "hoof": "#24170f", "red": "#c4162e", "gold": "#f2c14e"}


def _limb(pts: list[tuple[float, float]], widths: list[float]) -> str:
    """A tapered limb through its joints: a filled outline, rounded at the joints, either side of the bones."""
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        ax, ay = pts[max(0, i - 1)]
        bx, by = pts[min(len(pts) - 1, i + 1)]
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n * widths[i] / 2, dx / n * widths[i] / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))

    def smooth(side: list[tuple[float, float]]) -> str:
        d = f"{side[0][0]:.1f} {side[0][1]:.1f}"
        for (x0, y0), (x1, y1) in pairwise(side[1:]):
            d += f"Q{x0:.1f} {y0:.1f} {(x0 + x1) / 2:.1f} {(y0 + y1) / 2:.1f}"
        return d + f"L{side[-1][0]:.1f} {side[-1][1]:.1f}"
    return f"M{smooth(left)}L{smooth(right[::-1])}Z"


def _reindeer(x: float, y: float, rudolph: bool, animated: bool, phase: float) -> str:
    """A flying reindeer facing right, about 90 x 85 units: a deep chest and high withers, a shaggy cream
    ruff under the neck, a long head with a bridle, branching antlers, slender legs with pale socks
    and split hooves (a galloping stride when animated), a red harness with a blanket and gold bells."""
    c = REINDEER

    def stride(near: list, far: list) -> str:
        """Two pairs of legs, each one (fore, hind), as joints from the shoulder or hip to the hoof."""
        out = ""
        for legs, col in ((far, c["leg_far"]), (near, c["leg"])):
            shapes = _limb(legs[0], [11, 6, 3.4, 2.6]) + _limb(legs[1], [15, 7.4, 3.6, 2.6])
            socks = hooves = ""
            for leg in legs:
                (ax, ay), (bx, by) = leg[-2:]
                n = math.hypot(bx - ax, by - ay)
                ux, uy = (bx - ax) / n, (by - ay) / n
                socks += f"M{bx - ux * 4:.1f} {by - uy * 4:.1f}L{bx:.1f} {by:.1f}"
                hooves += (f"M{bx - uy * 1.5:.1f} {by + ux * 1.5:.1f}L{bx + uy * 1.5:.1f} {by - ux * 1.5:.1f}"
                           f"L{bx + ux * 4.4 + uy * 2:.1f} {by + uy * 4.4 - ux * 2:.1f}L{bx + ux * 4 - uy * 2.2:.1f} {by + uy * 4 + ux * 2.2:.1f}Z")
            out += (f'<path d="{shapes}" fill="{col}"/><path d="{socks}" stroke="{c["cream_low"]}" stroke-width="2.7"/>'
                    f'<path d="{hooves}" fill="{c["hoof"]}"/>')
        return out

    # joints of the near then the far pair of legs, stretched out and gathered under the body
    reach = [[[(49, 28), (59, 35), (68, 33), (76, 37)], [(16, 25), (10, 36), (-2, 38), (-11, 45)]],
             [[(47, 29), (57, 39), (65, 40), (72, 46)], [(20, 26), (16, 38), (5, 43), (-3, 51)]]]
    gather = [[[(49, 28), (56, 38), (49, 45), (42, 45)], [(16, 25), (21, 37), (14, 44), (20, 53)]],
              [[(47, 29), (50, 40), (43, 47), (36, 49)], [(20, 26), (27, 38), (21, 46), (28, 54)]]]
    if animated:  # stretched, halfway, gathered, halfway: one pose at a time
        half = [[[((x0 + x1) / 2, (y0 + y1) / 2 + 1) for (x0, y0), (x1, y1) in zip(a, b, strict=True)]
                 for a, b in zip(la, lb, strict=True)] for la, lb in zip(reach, gather, strict=True)]
        gait = "".join(
            f'<g opacity="{values[0]}">{stride(*pose)}<animate attributeName="opacity" values="{values}" dur="0.8s" '
            f'begin="{phase}s" calcMode="discrete" repeatCount="indefinite"/></g>'
            for pose, values in ((reach, "1;0;0;0"), (half, "0;1;0;1"), (gather, "0;0;1;0")))
    else:
        gait = stride(*reach)
    beam = "M60 -9C58 -16 51 -20 48 -28C46 -34 48 -40 53 -44"
    tines = "M56.6 -15C53 -16 50 -15.6 47 -17.6M50.6 -22.6C46 -23 43 -26 41.4 -30M47.4 -32C44.6 -34 43.4 -37 43.4 -40.6M49 -39.6C48 -42 48 -44.6 49 -47"
    near_beam = "M63 -9C63 -17 60 -22 61 -30C62 -37 67 -41 73 -43"
    near_tines = ("M62.6 -14C66 -17 70 -17 73.6 -20.4M62.6 -14C66 -14 69 -13.4 71.4 -15M60.8 -24C57 -26 55.4 -29 55 -33"
                  "M61.4 -31.6C65 -31 68 -32 70.6 -35M64 -37C63 -40.4 63.4 -43.4 65 -46.6M68.4 -41.4C69 -44 70.6 -46 73 -47.4")
    nose = ('<g transform="translate(-1.6 .4)"><circle cx="80" cy="2.4" r="3.4" fill="#ff1f2d"/><circle cx="80.4" cy="3.2" r="2.9" fill="#c80016" opacity="0.4"/>'
            '<ellipse cx="78.9" cy="1.1" rx="1.2" ry=".8" fill="#ffffff" opacity="0.95"/>'
            '<path d="M85.4 1.4l3.4 -.8M84.6 -2l2.6 -2.2M81.4 -3.6l.8 -3M85 5.2l3 1.6" stroke="#ff7a7a" stroke-width=".9" stroke-linecap="round"/></g>'
            if rudolph else f'<path d="M78.2 .2c3 -.4 4.2 1.8 3.2 3.8c-1.4 1.4 -3.2 .6 -3.8 -.8z" fill="{c["hoof"]}"/><path d="M79 .9q1 -.4 1.8 .3" stroke="#ffffff" stroke-width=".6" fill="none" opacity="0.5"/>')
    return (
        f'<g transform="translate({x} {y})" stroke-linecap="round">'
        # far antler, then the legs
        f'<g fill="none" stroke="{c["antler_dark"]}"><path d="{beam}" stroke-width="2.4"/><path d="{tines}" stroke-width="1.6"/></g>{gait}'
        # tail, body, haunch and shoulder muscles, pale belly
        f'<path d="M10 17C5 13 1 14 .4 18C3 18.4 5 20.6 8.6 23Z" fill="{c["cream"]}"/><path d="M10 16.4C6 12.6 2.6 12.6 .8 15.8C4 15.4 7 17.4 9 20Z" fill="{c["low"]}"/>'
        f'<path d="M7.6 24C6.6 16 13 12 21 12.6C28 13.4 33 14.4 39.6 12C46 9.6 52.6 11.4 55.4 17C58.4 24 56 32 49.6 34.6C44 36.4 38 34.6 32 33C26 31.8 22 33.6 17 33.4C11 33 8.4 30 7.6 24Z" fill="url(#hide)"/>'
        f'<path d="M22 32.2C28 30.6 38 32.6 46 33.2C50 33 53 31 55 28C53.6 33 50 36 45 36C38 36 31 32.8 22 33.4Z" fill="{c["cream_low"]}"/>'
        f'<path d="M9 19C16 17 24 21 24 30C23 33 19 35 15 34C10 32.6 7 26 9 19Z" fill="{c["top"]}" opacity="0.35"/>'
        f'<path d="M24.4 20C26.4 24 25.4 29 21.6 32.4M42 17C39.6 23 41 30 46 34" stroke="{c["low"]}" stroke-width="1.3" fill="none" opacity="0.55"/>'
        f'<path d="M12 15.4C18 12.6 25 14 31 14.4C35 14.6 38 13.4 41 12.2" stroke="#ffffff" stroke-width="1.1" fill="none" opacity="0.28"/>'
        f'<path d="M13 22l3 1.4M12.6 26l3 1.2M29 18l3.4 .6M30 23l3.4 .4M31 28l3 .2M18 18.6l3 1" stroke="{c["low"]}" stroke-width=".7" opacity="0.5"/>'
        # neck and shaggy ruff
        f'<path d="M40.6 13C47 7 51 -1 56 -8L67 0C64 8 62 18 58 27C50 29 43 23 40.6 13Z" fill="url(#hide)"/>'
        f'<path d="M66 .6C65 8 63 15 61.6 20l-1.2 -1.4l-.6 5.6l-1.8 -2l-.6 6l-2.2 -2.2l-1.6 6.2l-2 -3l-2.6 4.4C48 27 50 20 54 14C57 9 59.6 5 61 1.6Z" fill="{c["cream"]}"/>'
        f'<path d="M62.6 6C60 12 57.6 17 54.6 22M60 5.6C57 11 53.6 16 51.6 22M55.6 24l-2.4 5M51 24.6l-1 5" stroke="{c["cream_low"]}" stroke-width="1" fill="none"/>'
        # head: brow, long muzzle, paler round the eye and the lips, ear laid back
        f'<path d="M55.4 -4C55.6 -10.4 61 -12.6 66 -10C70.6 -7.4 75 -3 79.6 -.6C82.4 1 82.4 5.4 79.6 6.8C76.6 8 73.6 7.4 70.4 6.4C65.4 5 59.6 3.4 56.4 -.4Z" fill="url(#hide)"/>'
        f'<path d="M72 6.8C75 4.6 79 5 82 3.6C82 6.2 80 7.6 77.6 7.8C75.6 7.9 73.6 7.4 72 6.8Z" fill="{c["cream"]}"/><path d="M74.4 5.4q3.2 .6 6 -.6" stroke="{c["low"]}" stroke-width=".7" fill="none"/>'
        f'<ellipse cx="66.4" cy="-4.4" rx="3.2" ry="2.5" fill="{c["cream_low"]}" opacity="0.6"/><ellipse cx="66.6" cy="-4.4" rx="1.7" ry="1.9" fill="#1c0f08"/><circle cx="67.1" cy="-5.1" r=".6" fill="#ffffff"/>'
        f'<path d="M63.8 -5.8q2.4 -2 5 -.2" stroke="{c["low"]}" stroke-width=".9" fill="none"/>'
        f'<path d="M58.6 -8C54 -13 48.6 -13 45.6 -10C48.6 -6.4 53 -4.6 57.4 -4.8Z" fill="{c["fur"]}"/><path d="M56.4 -7.4C53.4 -10.4 50.4 -10.8 48 -9.8C50.4 -7.6 53 -6.4 56 -6.2Z" fill="{c["cream_low"]}"/>'
        f'{nose}'
        # near antler, lit on its upper edge
        f'<g fill="none" stroke="{c["antler_dark"]}"><path d="{near_beam}" stroke-width="3"/><path d="{near_tines}" stroke-width="2"/></g>'
        f'<g fill="none" stroke="{c["antler"]}" transform="translate(-.4 -.3)"><path d="{near_beam}" stroke-width="2.1"/><path d="{near_tines}" stroke-width="1.3"/></g>'
        # bridle, collar, blanket with a gold fringe, girth, bells
        f'<g fill="none" stroke="{c["red"]}"><path d="M73.6 -3.4C72 .4 72 3.4 73 7M61.6 -10.6C60.6 -5.6 61 -1 62.6 2.6M61.4 -2.4L72.4 1.6" stroke-width="1.6"/>'
        f'<path d="M43 10.4C43.6 20 48 28.6 56.6 31.4" stroke-width="4.4"/><path d="M31 32.6C29.6 26 29.6 20 30.6 14" stroke-width="2.6"/><path d="M31 23.6C37 24.6 42 23.4 46.4 21.4" stroke-width="2"/></g>'
        f'<path d="M23.4 12.4C28 14.2 34 14.4 39.4 11.8C40.4 16 40.4 19.6 39.8 22.6C34 24.6 28 24.2 22.8 22.2C22.4 18.6 22.6 15.4 23.4 12.4Z" fill="{c["red"]}"/>'
        f'<path d="M22.9 21.4C28 23.4 34 23.8 39.9 21.8" stroke="{c["gold"]}" stroke-width="1.5" fill="none"/><path d="M23.4 23v2M26 23.9v2M28.8 24.5v2M31.6 24.7v2M34.4 24.5v2M37.2 24v2M39.4 23.2v2" stroke="{c["gold"]}" stroke-width=".9"/>'
        f'<path d="M31.4 16.2l.9 1.9l2 .2l-1.5 1.4l.4 2l-1.8 -1l-1.8 1l.4 -2l-1.5 -1.4l2 -.2z" fill="{c["gold"]}"/>'
        f'<path d="M42 11.6C42.6 20.6 47 29.6 55.6 32.8" stroke="{c["gold"]}" stroke-width=".8" fill="none"/>'
        f'<path d="M43.6 14.6h0M45 19.4h0M47.4 23.8h0M50.8 27.6h0M55 30.4h0" stroke="#8a5f12" stroke-width="4.6"/><path d="M43.5 14.3h0M44.9 19.1h0M47.3 23.5h0M50.7 27.3h0M54.9 30.1h0" stroke="{c["gold"]}" stroke-width="3.8"/>'
        '<path d="M42.9 13.5h0M44.3 18.3h0M46.7 22.7h0M50.1 26.5h0M54.3 29.3h0" stroke="#ffffff" stroke-width="1.1" opacity="0.8"/></g>'
    )


def _fur(d: str, width: float) -> str:
    """White fur trim along a path: a soft shadow, the pile, and tufts bulging out of it."""
    return (f'<g fill="none" stroke-linecap="round"><path d="{d}" stroke="#b9c4d8" stroke-width="{width + 1.2}"/><path d="{d}" stroke="#ffffff" stroke-width="{width}"/>'
            f'<path d="{d}" stroke="#ffffff" stroke-width="{width + 1.8:.1f}" stroke-dasharray="0 {width * .62:.1f}"/>'
            f'<path d="{d}" stroke="#d5dcea" stroke-width="{width * .28:.1f}" stroke-dasharray="0.6 {width * .55:.1f}"/></g>')


def _santa() -> str:
    """Santa sitting in his sleigh, waving: a red coat with folds and fur, a black belt, a rosy laughing
    face with a long wavy beard, a floppy hat; the reins in his near mitten."""
    beard = ("M79.4 21C77.6 27 77 33 73.6 38.6C76 39 77.4 38.4 78.6 37.6C77.6 42 76.6 45 74.8 48C78.4 48 80.6 46.6 82.4 44.6C82.6 48.6 83.4 52 86.4 55.4"
             "C88.6 53.4 89.6 51.4 90.2 49C91.4 51.4 93 53 95.6 54C97 50.6 97.4 47.6 97.4 44.6C99.2 45.4 101 45.4 102.8 44.6C100.6 38 102.6 31 101.4 24.6C96 31 85 29.6 79.4 21Z")
    return (
        # far arm, waving
        '<path d="M97 45C104 43 110 37 112.6 28" stroke="#8f1226" stroke-width="10.5" fill="none" stroke-linecap="round"/>'
        '<path d="M96 43C103 41 108.6 35.6 111 28" stroke="#b81a30" stroke-width="6.4" fill="none" stroke-linecap="round"/>'
        + _fur("M108.4 26.6L117 29", 4.2) +
        '<path d="M109.4 24.6C107.6 18.6 108.4 12.4 112 10.8C113.6 10.2 114.4 11 114.8 12.2C117 11 119.4 12.4 119.6 15.6C119.8 19.6 118.6 23.4 117 26.8Z" fill="#1f6b3a"/>'
        '<path d="M109.6 21C106.4 20.4 104.4 17.8 105.2 16.2C106.4 14.8 109 16.4 110.4 18.6Z" fill="#1f6b3a"/><path d="M111 21C110.4 17 111 14 112.6 12.6M114.8 13C115.4 16 115.2 19 114.4 22"'
        ' stroke="#4fa06c" stroke-width=".9" fill="none" stroke-linecap="round"/>'
        # coat, folds, fur down the front, belt
        '<path d="M60 74C56.4 56 60 41 72 35.4C81 31.6 94 32 101 38.6C108 47 109 60 107 74Z" fill="url(#coat)"/>'
        '<path d="M65 46C62.4 54 62.6 62 64.6 70M70 52C68.4 58 69 64 71 70M102.6 46C104.6 52 105 58 104.4 64" stroke="#7a0d1f" stroke-width="1.5" fill="none" stroke-linecap="round" opacity="0.6"/>'
        '<path d="M66 41C69 37.6 73 35.8 77 35" stroke="#ff8f93" stroke-width="1.6" fill="none" stroke-linecap="round" opacity="0.6"/>'
        + _fur("M96.4 44C99.6 52 100.4 60 99.6 70", 5) +
        '<path d="M60.4 62.4C74 66 94 66 107.8 62V68C94 71.6 74 71.6 60.8 68.4Z" fill="#1d1512"/><path d="M61 63.8C74 67.2 94 67.2 107.4 63.4" stroke="#6b5a50" stroke-width=".8" fill="none"/>'
        '<path d="M94.4 62h9.4v8.4h-9.4z" fill="#8a5f12"/><path d="M93.8 61.4h9.4v8.4h-9.4z" fill="none" stroke="#f6cf66" stroke-width="2"/><path d="M98.4 65.6h5" stroke="#f6cf66" stroke-width="1.3"/>'
        # neck shadow, face
        '<path d="M80 20C79.4 11 85 7.6 91.4 8C98.4 8.6 102.4 13 102 21C101.6 29 97 33.4 91 33C84.6 32.6 80.6 28 80 20Z" fill="url(#skin)"/>'
        '<path d="M80.6 19.4C78.6 17.6 76.4 19 76.8 21.8C77.2 24.2 79.2 25.4 81 24.4Z" fill="#eeb08c"/><path d="M78.2 20.4q1.6 .4 1.6 2.4" stroke="#c97f5e" stroke-width=".7" fill="none"/>'
        '<ellipse cx="86.6" cy="24" rx="3.6" ry="2.6" fill="#ee6f6a" opacity="0.6"/><ellipse cx="99.4" cy="23.6" rx="2.2" ry="2.3" fill="#ee6f6a" opacity="0.55"/>'
        # beard, its waves and shade
        f'<path d="{beard}" fill="#b4bfd4" transform="translate(-.6 1)"/><path d="{beard}" fill="url(#beard)"/>'
        '<path d="M81.4 28C81 34 80.4 39 78.6 43.6M85 31C84.4 37 84 42 83.4 46.6M89 33C88.6 40 88 46 87 52M93 33C93.4 40 93.4 45 94.8 50M97.4 31.4C98 36 97.8 40 99.2 43.4M91 38C91.4 42 91 45 90.4 48"'
        ' stroke="#b9c4d8" stroke-width=".9" fill="none" stroke-linecap="round"/>'
        # laughing mouth, moustache, nose, eyes creased by the smile, bushy brows
        '<path d="M89.4 28.6C91.6 30 95.6 30 97.4 28.4C97 31.8 95 33.2 93 33.2C91 33 89.8 31.2 89.4 28.6Z" fill="#7c1420"/><path d="M91.4 32q1.8 -1.4 3.6 0q-1.8 1.4 -3.6 0z" fill="#e8747a"/>'
        '<path d="M94.4 25.8C91 24.6 87.6 26 85.4 28.6C83.8 30.2 81.8 30 80.6 28.8C81.2 32.2 84.6 33.6 88 32C90.6 30.8 92.6 29.4 94.4 28.6C96 29.4 97.6 30.6 99.4 30.8C101.8 31 103.4 29.4 103.4'
        ' 27C102.2 28 101 27.8 100 26.8C98.4 25.2 96.4 25 94.4 25.8Z" fill="#ffffff" stroke="#c3cddf" stroke-width=".6"/>'
        '<path d="M92.6 22.6C92.6 20 95 18.8 97 20C99.2 21.2 99 24.6 96.6 25.6C94.4 26.2 92.6 24.8 92.6 22.6Z" fill="#e98f78"/><path d="M95.2 20.8q1.4 -.6 2.2 .6" stroke="#ffffff" stroke-width="1" fill="none" stroke-linecap="round" opacity="0.7"/>'
        '<path d="M86.4 20.4q1.9 -2.8 4 -.2M97 19.4q1.6 -2.4 3.4 0" stroke="#2b1b14" stroke-width="1.4" fill="none" stroke-linecap="round"/><path d="M84.8 20.8l-1.6 -.6M85 22l-1.4 .4" stroke="#c97f5e" stroke-width=".6" stroke-linecap="round"/>'
        '<path d="M84.6 17.6C86.6 15 89.4 15 91.6 16.8M96.4 16.4C98.2 14.6 100.4 14.8 101.8 16.6" stroke="#ffffff" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
        # hat: crown, folds, the tip thrown back by the wind, fur band and pompom
        '<path d="M79.4 13C78.6 3 85 -4.6 93 -3.4C99.6 -2.4 103 4 102.8 12Z" fill="url(#coat)"/>'
        '<path d="M97 -1.6C88 -8.6 74 -8 66.4 1.4C64 4.4 62.8 8 62.4 11.6L67.4 12.8C69 8.6 72 6 76 5.8C78 7.6 79.4 9.6 80.4 12.4C84 6 90 2 97 -1.6Z" fill="#c81a32"/>'
        '<path d="M66 8.4C68.6 3.6 72.4 1.6 77 1.8M80.4 11C81.6 6.6 84.6 3.6 88.6 1.6M74 -1.4C78.6 -3.8 84 -4 88 -2.6" stroke="#7a0d1f" stroke-width="1.3" fill="none" stroke-linecap="round" opacity="0.65"/>'
        '<path d="M72 -2C78 -6 86 -6 92 -3.2" stroke="#ff8f93" stroke-width="1.2" fill="none" stroke-linecap="round" opacity="0.7"/>'
        + _fur("M80 13.4C86 9.6 96 9.4 102.8 12.8", 5.4) +
        '<g fill="none" stroke="#ffffff" stroke-linecap="round"><path d="M64 15h0" stroke="#b9c4d8" stroke-width="10.6"/><path d="M64 14.6h0" stroke-width="9"/><path d="M60.6 12.4h0M64 11h0M67.4'
        ' 12.6h0M68 16h0M65.6 18.6h0M61.6 18h0M60 15.2h0" stroke-width="3.6"/>'
        '<path d="M62.6 16.6q1.6 1 3.2 0M63 13.4q1.4 .8 2.6 0" stroke="#d5dcea" stroke-width=".9"/></g>'
        # near arm, holding the reins
        '<path d="M77 45C78 54 84 60 91 60C98 60 104 57.4 109 54.6" stroke="#7a0d1f" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>'
        '<path d="M77 44C78 53 84 58.6 91 58.8C98 58.8 104 56.4 108.6 53.6" stroke="#cf1c34" stroke-width="12" fill="none" stroke-linecap="round"/>'
        '<path d="M75 41C75.4 49 79 54.4 85 56M90 55.4C96 55.6 101 53.8 105.6 51.2" stroke="#ff8f93" stroke-width="1.6" fill="none" stroke-linecap="round" opacity="0.6"/>'
        '<path d="M84 63C86.4 60.6 87 58.4 86.8 56.4M89.6 64C90.8 61.6 91 60 90.6 58M79 53l3.4 -1.4" stroke="#7a0d1f" stroke-width="1.2" fill="none" stroke-linecap="round" opacity="0.7"/>'
        + _fur("M106.4 48.4L110.6 57.6", 4.6) +
        '<path d="M110.6 48.8C115.4 46.6 120.6 48.4 121 52C121.2 55.8 117 58.4 113 57.8C110.6 56 109.6 51.8 110.6 48.8Z" fill="#1f6b3a"/><path d="M112.4 49.4C114 46.4 117 46 118 47.6C118.4 49.6 116.4 51.2 114 51.6Z" fill="#2a8049"/>'
        '<path d="M115 53.4q3 .4 5 -1M114.6 55.8q2.6 .2 4.4 -1" stroke="#124425" stroke-width=".8" fill="none" stroke-linecap="round"/>'
    )


def _sack() -> str:
    """The bulging burlap sack: a teddy bear, a candy cane and presents peeping out of its rolled neck."""
    return (
        # presents and toys
        '<g transform="rotate(-14 26 8)"><path d="M17 -4h17v20h-17z" fill="#2f9e5b"/><path d="M29.6 -4h4.4v20h-4.4z" fill="#000000" opacity="0.2"/><path d="M23.6 -4h3.4v20h-3.4zM17 3.4h17v3h-17z" fill="#f2c14e"/>'
        '<path d="M25.3 -4c-3 -7 -9 -5 -7 -1.6c1.4 1.8 4.4 1.8 7 1.6c2.6 .2 5.6 .2 7 -1.6c2 -3.4 -4 -5.4 -7 1.6z" fill="#f2c14e"/></g>'
        '<g fill="none" stroke-linecap="round"><path d="M37 14V-5a4.6 4.6 0 0 1 9.2 0v2" stroke="#8d1424" stroke-width="4.8"/><path d="M37 14V-5a4.6 4.6 0 0 1 9.2 0v2" stroke="#ffffff" stroke-width="3.8"/>'
        '<path d="M37 14V-5a4.6 4.6 0 0 1 9.2 0v2" stroke="#d3152f" stroke-width="3.8" stroke-dasharray="2.4 2.8" stroke-linecap="butt"/></g>'
        '<path d="M43.6 3.4h0M54.6 2.6h0" stroke="#a9713f" stroke-width="6.6" stroke-linecap="round"/><path d="M43.6 3.4h0M54.6 2.6h0" stroke="#dcae7c" stroke-width="3" stroke-linecap="round"/>'
        '<circle cx="49.4" cy="9.6" r="7.8" fill="#b77d49"/><path d="M43.4 6C45 3 49 1.8 52.4 2.8" stroke="#d9a873" stroke-width="1.6" fill="none" stroke-linecap="round"/><ellipse cx="50" cy="12.2" rx="3.6" ry="2.9" fill="#ecc99d"/>'
        '<path d="M46.6 8h0M52.8 7.8h0" stroke="#24150c" stroke-width="1.8" stroke-linecap="round"/><path d="M49 11h2l-1 1.2zM50 12.2v1.4" fill="#24150c" stroke="#24150c" stroke-width=".7"/>'
        # the sack, creased, tied with a gold cord
        '<path d="M17.4 26C8 34 5.4 50 10 66H62C67 50 64 34 55 25.4C46 21 27 21 17.4 26Z" fill="url(#sack)"/>'
        '<path d="M14.6 23C13.4 18 17 15.6 21 17.4C24 13.6 29 14 31 16.6C35 13.2 40 13.6 42.6 16.8C47 14 52 15 53.8 18C58 17 60 20.6 58 24.4C46 28.6 26 28.6 14.6 23Z" fill="#a87650"/>'
        '<path d="M20 18.6l1.4 5M31 17.6l-.4 7M42.4 17.8l-.6 7M53 19l-2 5M22 30C16 38 14.4 50 16 62M31 30C28 40 28 52 30 64M42 30C46 40 46.6 52 45 64M51 29.6C57 38 59 48 58 60" stroke="#5a371f"'
        ' stroke-width="1.2" fill="none" stroke-linecap="round" opacity="0.65"/>'
        '<path d="M19 32C14 40 12.6 48 13.4 56" stroke="#d8aa7e" stroke-width="1.6" fill="none" stroke-linecap="round" opacity="0.6"/>'
        '<path d="M15.6 25.6C27 30.4 46 30.4 57 26" stroke="#8a5f12" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M15.6 25.2C27 30 46 30 57 25.6" stroke="#f2c14e" stroke-width="1.8" stroke-dasharray="1.6 1.1" fill="none"/>'
        # a patch
        '<path d="M33 40l9.6 -1.4l1.4 9l-9.6 1.6z" fill="#b23a48"/><path d="M34 41l7.8 -1.2l1.2 7.2l-7.8 1.2z" fill="none" stroke="#f3d9b8" stroke-width=".8" stroke-dasharray="1.6 1.2"/>'
    )


def _sleigh_body() -> str:
    """The sleigh: lacquered red, high curled ends, gold mouldings and scrollwork, a fir swag with
    berries, a brass lantern, and wrought runners sweeping up at the front."""
    side = ("M7 38C15 35 20 45 27 54C34 62.6 46 65 60 65H99C114 65 122 57 131 46C137 38.6 146 34 153 39.6C151 55 141 85 123 94"
            "C118.6 96.4 112 97 106 97H36C21 97 15 88 11.6 74C8 60 3 49 7 38Z")
    rim = "M7 38C15 35 20 45 27 54C34 62.6 46 65 60 65H99C114 65 122 57 131 46C137 38.6 146 34 153 39.6"
    runner = "M-6 110H124C148 110 163 99 162 84C161 75 151 74.6 151 82C151 86 155.4 87 156.6 84"
    legs = "M32 96C27 101 27 105 30 110M36 96C42 101 42 105 38 110M70 97C65 101 65 105 68 110M74 97C80 101 80 105 76 110M110 96C105 101 105 105 108 110M114 96C121 100 122 105 118 110"
    scroll = "M{0} 82c2 -9 14 -10 15 -2c.4 5.4 -7.4 6 -7.6 1.4c0 -2.6 3.2 -3 3.8 -1M{0} 82c-2 -9 -14 -10 -15 -2c-.4 5.4 7.4 6 7.6 1.4c0 -2.6 -3.2 -3 -3.8 -1M{0} 82v6"
    swags = [(27, 57, 60, 66), (60, 66, 95, 66), (95, 66, 128, 52)]
    needles, berries = "", ""
    rnd = random.Random(3)
    for x0, y0, x1, y1 in swags:
        for i in range(34):
            u = i / 33
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 26 * u * (1 - u)
            for _ in range(2):
                a = rnd.uniform(0, math.tau)
                needles += f"M{x:.1f} {y:.1f}l{4.2 * math.cos(a):.1f} {3.4 * math.sin(a):.1f}"
            if i % 7 == 3:
                berries += f"M{x:.1f} {y + rnd.uniform(-1, 1):.1f}h0"
    bows = "".join(f"M{x} {y}c-2 -5 -8 -4 -7 -.6c.8 2.2 4.6 2 7 .6c2.4 1.4 6.2 1.6 7 -.6c1 -3.4 -5 -4.4 -7 .6zM{x} {y}l-3.4 6l2.4 -.6l1 -4l1 4l2.4 .6z" for x, y in ((60, 66), (95, 66)))
    return (
        # runners and their wrought legs
        f'<g fill="none" stroke-linecap="round"><path d="{legs}" stroke="#8a5f12" stroke-width="3"/><path d="{legs}" stroke="#e0aa3c" stroke-width="1.7"/>'
        f'<path d="{runner}" stroke="#7d5410" stroke-width="5"/><path d="{runner}" stroke="#e9b949" stroke-width="3.4" transform="translate(0 -.4)"/><path d="M-5 108.6H124C142 108.6 158 101 160 88" stroke="#fff2c2" stroke-width="1"/>'
        '<path d="M126 92C136 92 146 88 151 82" stroke="#b9862a" stroke-width="2.2"/></g>'
        # body: lacquer, reflection, underside in shade
        f'<path d="{side}" fill="url(#lacquer)"/>'
        '<path d="M14 72C17 86 23 93 36 93H106C114 93 120 92 125 87C121 94 114 97 106 97H36C22 97 16 87 14 72Z" fill="#4d0713" opacity="0.6"/>'
        '<path d="M12 45C17 51 22 61 31 66C40 70.6 50 71 60 71H100C116 71 127 62 135 51C139 46 144 43 148.6 43C142 57 131 72 116 76C96 80 50 79 34 76C22 73 15 58 12 45Z" fill="#ffffff" opacity="0.13"/>'
        # inset gold line and scrollwork
        '<path d="M18 66C21 82 26 90 37 90H105C120 90 134 74 143 53" stroke="#e0aa3c" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
        f'<path d="{scroll.format(44)}{scroll.format(78)}{scroll.format(111)}" stroke="#f6cf66" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
        # moulding along the rim, curled at both ends
        f'<g fill="none" stroke-linecap="round"><path d="{rim}M7 38C1 40 -3 35 0 31C3 28 7 31 5 34M153 39.6C159 38 160 31 155 29.6C151 29 150 34 153.4 34.6" stroke="#8a5f12" stroke-width="4.4"/>'
        f'<path d="{rim}M7 38C1 40 -3 35 0 31C3 28 7 31 5 34M153 39.6C159 38 160 31 155 29.6C151 29 150 34 153.4 34.6" stroke="#f0bf4c" stroke-width="3"/>'
        '<path d="M12 38.6C18 41 22 48 28 54.4C35 61 46 63.8 60 63.8H98C112 63.8 121 56 130 45.4C136 38 143 35.6 149 37" stroke="#fff2c2" stroke-width=".9"/></g>'
        # fir swags, berries, bows
        f'<path d="{needles}" stroke="#0f4a28" stroke-width="1.7" stroke-linecap="round"/><path d="{needles}" stroke="#2f8a4c" stroke-width=".8" stroke-linecap="round" transform="translate(-.3 -.5)"/>'
        f'<path d="{berries}" stroke="#ff4b57" stroke-width="2.6" stroke-linecap="round"/><path d="{bows}" fill="#f2c14e" stroke="#a8741a" stroke-width=".5"/>'
        # lantern on its bracket
        '<path d="M140 41V25C140 21 146 20 147 24" stroke="#8a5f12" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
        '<path d="M143.4 28h7.2l1.4 10h-10z" fill="url(#flame)" stroke="#a8741a" stroke-width="1"/><path d="M142.6 28h8.8l-2.6 -3.6h-3.6zM141.4 38h11.2v2h-11.2z" fill="#e0aa3c"/><path d="M147 28v10" stroke="#a8741a" stroke-width=".7"/>'
        '<path d="M147 36.6c-1.8 -1.6 -1.4 -4 0 -6c1.4 2 1.8 4.4 0 6z" fill="#fffbe6"/>'
    )


def sleigh(animated: bool = True) -> str:
    """Santa in his sleigh pulled by two reindeer, flying right; about 340 x 110 units."""

    def fade(name: str, *stops: str, across: str = 'x2="0" y2="1"') -> str:
        return (f'<linearGradient id="{name}" {across}>' + "".join(f'<stop offset="{i / (len(stops) - 1):g}" stop-color="{c}"/>' for i, c in enumerate(stops))
                + "</linearGradient>")
    defs = (fade("hide", REINDEER["top"], REINDEER["fur"], REINDEER["low"])
            + fade("coat", "#8f1226", "#cf1c34", "#e2354a", "#b81a30", across='x2="1" y2=".25"') + fade("skin", "#f8d3b4", "#eeb08c")
            + fade("beard", "#ffffff", "#f4f7fc", "#d3dbea") + fade("sack", "#b98558", "#8f603b", "#5f3c22", across='x2=".6" y2="1"')
            + fade("lacquer", "#e83a4c", "#c4162e", "#7a0a1c") + fade("flame", "#ffe9a0", "#ffb83d"))
    # stardust streaming behind the runners
    rnd = random.Random(8)
    dust = "".join(f"M{-8 - d:.0f} {96 + 14 * math.sin(d / 34) + rnd.uniform(-1, 1) * (4 + d * .1):.0f}h0" for d in (rnd.uniform(0, 1) ** 1.4 * 170 for _ in range(60)))
    sparkles = f'<path d="{dust}" stroke="#ffe08a" stroke-width="1.7" stroke-linecap="round" opacity="0.8"/>'
    for i, (sx, sy, r) in enumerate([(-18, 96, 7), (-46, 108, 5), (-70, 98, 6), (-102, 88, 4.4), (-130, 98, 3.6), (-34, 84, 3.6)]):
        w = r * .16
        sparkles += (f'<path d="M{sx} {sy - r}Q{sx + w:.1f} {sy - w:.1f} {sx + r} {sy}Q{sx + w:.1f} {sy + w:.1f} {sx} {sy + r}Q{sx - w:.1f} {sy + w:.1f} {sx - r} {sy}Q{sx - w:.1f} {sy - w:.1f} {sx} {sy - r}Z" '
                     f'fill="#ffe08a" opacity="{1 - i * 0.1:.1f}">{twinkle(i * 0.25, 1.2, animated)}</path>')
    # one behind the other, well apart: side by side they would look like a ghost image at this size
    team = _reindeer(172, 50, False, animated, 0.4) + _reindeer(264, 36, True, animated, 0)
    return (
        f"<defs>{defs}</defs>{sparkles}"
        # the far side of the sleigh and its padded seat
        '<path d="M10 40C18 34 26 44 32 52L120 56C128 48 136 36 146 34L150 42L120 76H30Z" fill="#5c0a18"/>'
        # traces from the sleigh to the harnesses
        '<path d="M140 78C164 84 186 80 202 74M202 74C232 78 266 70 294 60" stroke="#7a4a22" stroke-width="2" fill="none"/>'
        f"{_sack()}{_santa()}{_sleigh_body()}{team}"
        '<path d="M119 52C150 66 180 66 202 63C220 60 236 56 245 54M119 53C154 58 236 58 294 49C312 46 328 42 337 38" stroke="#5a2f14" stroke-width="1.7" fill="none"/>'
        '<path d="M119 51.6C150 65.6 180 65.6 202 62.6C220 59.6 236 55.6 245 53.6M119 52.6C154 57.6 236 57.6 294 48.6C312 45.6 328 41.6 337 37.6" stroke="#c98a45" stroke-width=".9" fill="none"/>'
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
        # a soft halo fading out (ha-seasons: a gradient instead of ha-christmas's flat disc)
        halo = "".join(f'<stop offset="{at}" stop-color="{s["moon"]}" stop-opacity="{s["moon_opacity"] * o:.3f}"/>' for at, o in ((.2, .3), (.34, .17), (.52, .08), (.74, .025), (1, 0)))
        parts.append(f'<radialGradient id="moonhalo">{halo}</radialGradient><circle cx="1280" cy="170" r="280" fill="url(#moonhalo)"/>' + lunar(1280, 170, 64, s["moon"], s["seas"], s["moon_opacity"]))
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
            '<g><animateTransform attributeName="transform" type="translate" values="-480 300;1900 240" dur="30s" repeatCount="indefinite"/>'
            '<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -14;0 0" dur="3s" repeatCount="indefinite"/>'
            f'<g transform="scale(1.3)">{sleigh()}</g></g></g>'
        )
    else:  # still scene: settled snow field, Santa caught in mid-flight
        parts.append(f'<g fill="{s["snow"]}" opacity="{s["snow_opacity"]}"{stroke}>{field}</g>')
        parts.append(f'<g transform="translate(1010 300) scale(1.3)">{sleigh(False)}</g>')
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


def _snowy_firs(rnd: random.Random) -> tuple[str, str, str, str, str]:
    """Firs loaded with snow on the middle hill: (boughs, snow lying on them, shadows on the slope,
    shaded side of the snow, needles showing through)."""
    boughs, snow, shadows, shaded, needles = "", "", "", "", ""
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
            # the side away from the moon is blue; sprigs poke through the load
            shaded += f"M{x + w * .1:.1f} {top + h * .05:.1f}L{x + w * .92:.1f} {low - h * .035:.1f}q{-w * .24:.1f} {h * .03:.1f} {-w * .5:.1f} {h * .01:.1f}q{-w * .1:.1f} {h * .03:.1f} {-w * .26:.1f} {h * .035:.1f}z"
            for _ in range(2 + k):
                u = rnd.uniform(-.72, .72)
                a, b = x + w * u, top + (low - top) * rnd.uniform(max(.35, abs(u) + .14), .94)
                needles += f"M{a:.1f} {b:.1f}l{2.2 * u - 1.6:.1f} {h * .022:.1f}M{a:.1f} {b:.1f}l{2.2 * u + 1.6:.1f} {h * .022:.1f}"
    return boughs, snow, shadows, shaded, needles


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
    boughs, snow, shadows, shaded, needles = _snowy_firs(rnd)

    def fade(name: str, top: str, bottom: str) -> str:
        return (f'<linearGradient id="{name}" x2="0" y2="1"><stop stop-color="{top}"/>'
                f'<stop offset="1" stop-color="{bottom}"/></linearGradient>')

    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {GROUND_TOP} 1600 {GROUND_BOTTOM - GROUND_TOP}">',
         fade("far", g["far"], g["back"]), fade("mid", g["back"], g["shade"]), fade("near", g["front"], g["back"]),
         *(f'<radialGradient id="{name}"><stop offset="0.25" stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
           for name, c, o in (("lit", g["front"], 1), ("lee", g["shade"], 0.9))),
         f'<path d="{_far_wood(rnd)}" fill="{g["wood"]}"/><path d="{_slope("far")}" fill="url(#far)"/>',
         f'<path d="{_slope("mid")}" fill="url(#mid)"/><path d="{_slope("mid", False)}" stroke="{g["front"]}" stroke-width="2" fill="none" opacity="0.5"/>',
         f'<path d="{shadows}" fill="{g["hollow"]}" opacity="0.5"/><path d="{boughs}" fill="{g["fir"]}"/><path d="{snow}" fill="{g["front"]}"/>'
         f'<path d="{shaded}" fill="{g["shade"]}"/><path d="{needles}" stroke="{g["fir"]}" stroke-width="1" stroke-linecap="round" fill="none"/>',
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


def layers(mode: str, animated: bool, url) -> list[str]:
    """The scenery layers of ha-panel-background (tree, snowy ground, sky), sized as in
    ha-christmas: viewport units measured from the top, so they stay put behind every page.
    Animated, the twinkling lights are a layer of their own over the still tree: the browser redraws
    only them. `url(part, svg)` gives the address of a drawing."""
    v = STARRY_NIGHT[mode]
    tree, ground = "min(46vh, 440px)", "17.5vw"
    return [
        *(f'right 4vw top calc(98vh - {tree}) / auto {tree} no-repeat fixed url("{url(f"tree-{part}", tree_svg(v["tree"], animated, part))}")'
          for part in (("motion", "base") if animated else ("all",))),
        f'left top calc(100vh - {ground}) / 100vw auto no-repeat fixed url("{url("ground", ground_svg(v["ground"]))}")',
        f'center top / max(100vw, 177.78vh) auto no-repeat fixed url("{url("sky" if animated else "sky-all", sky_svg(v["sky"], animated))}")',
    ]
