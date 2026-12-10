#!/usr/bin/env python3
"""Seasonal scenery for the ha-seasons themes: one SVG scene per period and mode.

Each scene is drawn on a 720 x 480 canvas, anchored bottom-right (`xMaxYMax slice`) so the main
subject stays in view on a phone, and animated with SMIL (which browsers run inside background
images). With `ANIMATED = False` the same scene is drawn still, for the Lite themes: every moving
element keeps a resting position of its own.
"""
from __future__ import annotations

import math
import random
import re
import sys
from pathlib import Path

W, H = 720, 480
ANIMATED = True


# ----------------------------------------------------------------------------- helpers
def f(v: float) -> str:
    t = f"{v:.1f}"
    return t[:-2] if t.endswith(".0") else t


def ridge(y: float, amp: float, n: int, seed: int, bottom: float = H) -> str:
    """Smooth hill line across the width (Catmull-Rom -> cubic), closed to the bottom."""
    r = random.Random(seed)
    pts = [(-40 + i * (W + 80) / n, y + r.uniform(-amp, amp)) for i in range(n + 1)]
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}"
    return d + f" V{f(bottom)} H-40Z"


def ridge_y(y: float, amp: float, n: int, seed: int, x: float) -> float:
    r = random.Random(seed)
    pts = [(-40 + i * (W + 80) / n, y + r.uniform(-amp, amp)) for i in range(n + 1)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 <= x <= x2:
            t = (x - x1) / (x2 - x1)
            t = t * t * (3 - 2 * t)
            return y1 + (y2 - y1) * t
    return y


def stars(n: int, seed: int, color: str, y_max: float = 300) -> str:
    r = random.Random(seed)
    out = [f'<g fill="{color}">']
    for i in range(n):
        x, y, rad = r.uniform(0, W), r.uniform(0, y_max), r.choice([0.6, 0.8, 1, 1.2, 1.6])
        anim = ""
        if i % 4 == 0:
            anim = (f'<animate attributeName="opacity" values="1;0.2;1" dur="{f(r.uniform(1.6, 3.2))}s" '
                    f'begin="-{f(r.uniform(0, 3))}s" repeatCount="indefinite"/>')
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{rad}" opacity="{f(r.uniform(0.5, 1))}">{anim}</circle>')
    out.append("</g>")
    return "".join(out)


def moon(x: float, y: float, r: float, color: str, glow: str, crescent_bg: str | None = None) -> str:
    s = (f'<circle cx="{x}" cy="{y}" r="{r * 2.4}" fill="{glow}" opacity="0.08"/>'
         f'<circle cx="{x}" cy="{y}" r="{r * 1.6}" fill="{glow}" opacity="0.12"/>'
         f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'
         f'<circle cx="{x - r * .3}" cy="{y - r * .2}" r="{r * .18}" fill="#000" opacity="0.05"/>'
         f'<circle cx="{x + r * .35}" cy="{y + r * .3}" r="{r * .12}" fill="#000" opacity="0.05"/>')
    if crescent_bg:
        s += f'<circle cx="{x + r * .45}" cy="{y - r * .25}" r="{r * .95}" fill="{crescent_bg}"/>'
    return s


def cloud(x: float, y: float, s: float, fill: str, op: float = 1, drift: float = 30, dur: float = 60) -> str:
    blobs = [(-30, 6, 18), (-10, -6, 24), (16, -2, 20), (36, 8, 14), (4, 10, 18)]
    c = "".join(f'<circle cx="{f(dx * s)}" cy="{f(dy * s)}" r="{f(rr * s)}"/>' for dx, dy, rr in blobs)
    c += f'<rect x="{f(-44 * s)}" y="{f(8 * s)}" width="{f(92 * s)}" height="{f(14 * s)}" rx="{f(7 * s)}"/>'
    return (f'<g opacity="{op}" transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" '
            f'values="{x} {y};{x + drift} {y};{x} {y}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<g fill="{fill}">{c}</g></g>')


def falling(shape: str, x: float, dx: float, dur: float, delay: float, spin: bool = True,
            y0: float = -30, y1: float = H + 30) -> str:
    rot = (f'<animateTransform attributeName="transform" type="rotate" values="0;360" '
           f'dur="{f(dur / 2)}s" repeatCount="indefinite"/>') if spin else ""
    k = (delay % dur) / dur
    sx, sy = x + dx * k, y0 + (y1 - y0) * k
    return (f'<g transform="translate({f(sx)} {f(sy)})"><animateTransform attributeName="transform" type="translate" '
            f'values="{f(x)} {f(y0)};{f(x + dx * .5 + 12)} {f((y0 + y1) / 2)};{f(x + dx)} {f(y1)}" '
            f'dur="{f(dur)}s" begin="-{f(delay)}s" repeatCount="indefinite"/>'
            f'<g>{rot}{shape}</g></g>')


def twinkle(dur: float, delay: float, lo: float = 0.25) -> str:
    return (f'<animate attributeName="opacity" values="1;{lo};1" dur="{f(dur)}s" '
            f'begin="-{f(delay)}s" repeatCount="indefinite"/>')


def tapered(x1, y1, x2, y2, w1, w2, color, bend=0.0) -> str:
    """Tapered branch/trunk as a filled quad with a slight bend."""
    ang = math.atan2(y2 - y1, x2 - x1) + math.pi / 2
    ox1, oy1 = math.cos(ang) * w1 / 2, math.sin(ang) * w1 / 2
    ox2, oy2 = math.cos(ang) * w2 / 2, math.sin(ang) * w2 / 2
    mx, my = (x1 + x2) / 2 + math.cos(ang) * bend, (y1 + y2) / 2 + math.sin(ang) * bend
    return (f'<path d="M{f(x1 + ox1)} {f(y1 + oy1)} Q{f(mx + (ox1 + ox2) / 2)} {f(my + (oy1 + oy2) / 2)} '
            f'{f(x2 + ox2)} {f(y2 + oy2)} L{f(x2 - ox2)} {f(y2 - oy2)} Q{f(mx - (ox1 + ox2) / 2)} '
            f'{f(my - (oy1 + oy2) / 2)} {f(x1 - ox1)} {f(y1 - oy1)}Z" fill="{color}"/>')


def canopy(cx, cy, rx, ry, n, colors, seed, rmin=5, rmax=11, shadow=None, hi=None) -> str:
    r = random.Random(seed)
    out = []
    if shadow:
        out.append(f'<ellipse cx="{cx}" cy="{cy + ry * .15}" rx="{rx * .95}" ry="{ry * .85}" fill="{shadow}"/>')
    pts = []
    for _ in range(n):
        a, d = r.uniform(0, 2 * math.pi), math.sqrt(r.random())
        pts.append((cx + math.cos(a) * rx * d, cy + math.sin(a) * ry * d, r.uniform(rmin, rmax), r.choice(colors)))
    pts.sort(key=lambda p: p[1])
    for x, y, rr, c in pts:
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rr)}" fill="{c}"/>')
    if hi:
        for x, y, rr, _ in pts[: n // 5]:
            out.append(f'<circle cx="{f(x - rr * .3)}" cy="{f(y - rr * .35)}" r="{f(rr * .35)}" fill="{hi}" opacity="0.6"/>')
    return "".join(out)


def grass(seed, y0, y1, n, colors, h=(6, 14)) -> str:
    r = random.Random(seed)
    paths = {c: [] for c in colors}
    for _ in range(n):
        x, y = r.uniform(0, W), r.uniform(y0, y1)
        hh, lean = r.uniform(*h), r.uniform(-4, 4)
        paths[r.choice(colors)].append(f"M{round(x)} {round(y)}q{round(lean * .3)} {round(-hh * .6)} {round(lean)} {round(-hh)}")
    return "".join(f'<path d="{"".join(d)}" stroke="{c}" stroke-width="1.6" stroke-linecap="round" fill="none"/>' for c, d in paths.items() if d)


def svg(inner: str, defs: str = "") -> str:
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMaxYMax slice">'
         + (f"<defs>{defs}</defs>" if defs else "") + inner + "</svg>")
    if not ANIMATED:
        s = re.sub(r"<animate(Transform)?\b[^>]*/>", "", s)
    return s


def lin(id_, stops, x2=0, y2=1) -> str:
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{st}</linearGradient>'


def rad(id_, stops) -> str:
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{id_}">{st}</radialGradient>'


# ----------------------------------------------------------------------------- trees, bunny
def _i(v):
    t = f"{v:.1f}"
    return t[:-2] if t.endswith(".0") else t


def _n(v):
    """Whole units: dense geometry (leaves, distant trees) needs no sub-unit precision."""
    return str(round(v))


def tree(cx, base, height, bark, bark_hi, leaf_cols, seed, depth=6, leaves_per=12,
         leaf_rx=(3, 5), spread=0.9, sway=True, trunk=.3, clump=19):
    """Recursive tree: tapered limbs, leaf clumps lit from the top-left.

    leaf_cols: [shadow, dark, mid, light, highlight]
    """
    r = random.Random(seed)
    limbs, tips, mids = [], [], []

    def branch(x, y, ang, length, width, d):
        bend = r.uniform(-.25, .25)
        x2 = x + math.cos(ang) * length
        y2 = y + math.sin(ang) * length
        mx = (x + x2) / 2 + math.cos(ang + math.pi / 2) * length * bend * .3
        my = (y + y2) / 2 + math.sin(ang + math.pi / 2) * length * bend * .3
        w2 = width * .66
        nx, ny = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
        limbs.append((d, f'M{_n(x + nx * width / 2)} {_n(y + ny * width / 2)} Q{_n(mx + nx * (width + w2) / 4)} {_n(my + ny * (width + w2) / 4)} '
                         f'{_n(x2 + nx * w2 / 2)} {_n(y2 + ny * w2 / 2)} L{_n(x2 - nx * w2 / 2)} {_n(y2 - ny * w2 / 2)} '
                         f'Q{_n(mx - nx * (width + w2) / 4)} {_n(my - ny * (width + w2) / 4)} {_n(x - nx * width / 2)} {_n(y - ny * width / 2)}Z',
                      (x, y, x2, y2, width, mx, my)))
        if d == 0:
            tips.append((x2, y2))
            return
        if d <= 2:
            mids.append(((x + x2) / 2, (y + y2) / 2))
        n = 2 if r.random() < .85 else 3
        for k in range(n):
            da = (k - (n - 1) / 2) * r.uniform(.35, .6) * spread + r.uniform(-.15, .15)
            # pull limbs upward a bit
            na = ang + da
            na += (-math.pi / 2 - na) * .14
            branch(x2, y2, na, length * r.uniform(.68, .8), w2, d - 1)

    trunk_len = height * trunk
    branch(cx, base, -math.pi / 2 + r.uniform(-.05, .05), trunk_len, height * .085, depth)

    pts = tips + mids
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ccx, ccy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    R = max(max(xs) - min(xs), max(ys) - min(ys)) / 2 or 1

    out = [f'<ellipse cx="{_i(cx)}" cy="{_i(base + 2)}" rx="{_i(R * .9)}" ry="{_i(height * .03 + 3)}" fill="#000" opacity="0.13"/>']
    # back shadow mass so the crown has volume
    back = []
    for (x, y) in pts:
        bx, by = x + (ccx - x) * .35, y + (ccy - y) * .35
        back.append(f'<circle cx="{_n(bx + r.uniform(-3, 3))}" cy="{_n(by + r.uniform(0, 4))}" r="{_n(r.uniform(clump * .55, clump * .75))}"/>')
    # limbs (thick first), with a lit edge on the trunk
    # limbs: thick ones as tapered shapes (one path), thin ones as a single stroked path
    thick, thin = [], []
    hi = []
    for d, p, (x, y, x2, y2, w, mx, my) in sorted(limbs, key=lambda t: -t[0]):
        if w >= 4:
            thick.append(p)
            if w > 7:
                hi.append(f"M{_n(x - w * .25)} {_n(y)}L{_n(x2 - w * .2)} {_n(y2)}")
        else:
            thin.append(f"M{_n(x)} {_n(y)}Q{_n(mx)} {_n(my)} {_n(x2)} {_n(y2)}")
    limb_svg = [f'<path d="{"".join(thick)}" fill="{bark}"/>']
    if thin:
        limb_svg.append(f'<path d="{"".join(thin)}" stroke="{bark}" stroke-width="2.2" stroke-linecap="round" fill="none"/>')
    if hi:
        limb_svg.append(f'<path d="{"".join(hi)}" stroke="{bark_hi}" stroke-width="2" stroke-linecap="round" opacity="0.5"/>')
    # leaves: short round-capped strokes, one path per shade (compact, still reads as foliage)
    groups = {1: [], 2: [], 3: [], 4: []}
    widths = {1: [], 2: [], 3: [], 4: []}
    for (x, y) in pts:
        for _ in range(leaves_per):
            a, dist = r.uniform(0, 2 * math.pi), r.uniform(0, 1) ** .7 * clump
            lx, ly = x + math.cos(a) * dist, y + math.sin(a) * dist * .85
            light = (-(lx - ccx) * .55 - (ly - ccy) * .85) / R + r.uniform(-.35, .35)
            idx = 1 if light < -.45 else 2 if light < .15 else 3 if light < .65 else 4
            rx = r.uniform(*leaf_rx)
            ang = r.uniform(0, math.pi)
            groups[idx].append(f"M{_n(lx)} {_n(ly)}l{_n(math.cos(ang) * rx)} {_n(math.sin(ang) * rx)}")
            widths[idx].append(rx)
    crown = f'<g fill="{leaf_cols[1]}">{"".join(back)}</g>'
    for idx in (1, 2, 3, 4):
        if groups[idx]:
            w = sum(widths[idx]) / len(widths[idx]) * 1.6
            crown += f'<path d="{"".join(groups[idx])}" stroke="{leaf_cols[idx]}" stroke-width="{_i(w)}" stroke-linecap="round"/>'
    if sway:
        crown = (f'<g><animateTransform attributeName="transform" type="rotate" values="-0.6 {_i(cx)} {_i(base)};0.6 {_i(cx)} {_i(base)};-0.6 {_i(cx)} {_i(base)}" '
                 f'dur="7s" repeatCount="indefinite"/>{crown}</g>')
    return "".join(out) + "".join(limb_svg) + crown


def bunny(x, y, s, dark, uid):
    if dark:
        fur, shade, light, ear_in, tail, eye = "#8c7765", "#6a5748", "#b9a58f", "#b88686", "#d9d2c8", "#140e0c"
    else:
        fur, shade, light, ear_in, tail, eye = "#c8a582", "#a2805f", "#efdcc4", "#efb3b3", "#ffffff", "#2a1d18"
    g = f"bun{uid}"
    defs = (f'<radialGradient id="{g}" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="{light}"/>'
            f'<stop offset="0.55" stop-color="{fur}"/><stop offset="1" stop-color="{shade}"/></radialGradient>')
    F = f"url(#{g})"
    b = [defs,
         '<ellipse cx="0" cy="2" rx="60" ry="7" fill="#000" opacity="0.14"/>',
         # tail
         f'<circle cx="-50" cy="-26" r="11" fill="{tail}"/><circle cx="-56" cy="-30" r="7" fill="{tail}"/><circle cx="-46" cy="-34" r="7" fill="{tail}"/>',
         # body
         f'<path d="M-46 0 C-62 -12 -58 -52 -30 -62 C-8 -70 14 -62 22 -46 C30 -30 32 -12 26 0Z" fill="{F}"/>',
         # haunch
         f'<path d="M-44 -12 C-40 -34 -14 -40 -4 -20" stroke="{shade}" stroke-width="3" fill="none" opacity="0.35" stroke-linecap="round"/>',
         f'<ellipse cx="-14" cy="-3" rx="24" ry="5.5" fill="{fur}"/><ellipse cx="-4" cy="-2" rx="12" ry="3.4" fill="{light}" opacity="0.6"/>',
         # chest + front paws
         f'<path d="M8 -46 C24 -40 30 -20 26 0 L12 0 C14 -16 8 -30 2 -40Z" fill="{light}" opacity="0.85"/>',
         f'<ellipse cx="24" cy="-3" rx="8" ry="4" fill="{fur}"/><ellipse cx="14" cy="-2.5" rx="7" ry="3.6" fill="{light}"/>',
         # ears (back ear, then head, then front ear)
         f'<path d="M18 -80 C8 -108 4 -134 12 -138 C22 -140 30 -110 28 -84Z" fill="{shade}"/>',
         f'<path d="M10 -58 C6 -80 28 -94 46 -86 C58 -80 64 -66 56 -56 C48 -48 24 -44 10 -58Z" fill="{F}"/>',
         f'<g><animateTransform attributeName="transform" type="rotate" values="0 34 -84;-6 34 -84;0 34 -84;0 34 -84" keyTimes="0;0.1;0.2;1" dur="5s" repeatCount="indefinite"/>'
         f'<path d="M26 -84 C24 -114 30 -142 40 -142 C50 -140 44 -110 38 -84Z" fill="{fur}"/>'
         f'<path d="M30 -88 C29 -112 33 -134 39 -135 C44 -133 39 -110 35 -88Z" fill="{ear_in}"/>'
         f'<path d="M27 -86 C26 -110 30 -136 38 -140" stroke="{light}" stroke-width="1.4" fill="none" opacity="0.7"/></g>',
         # cheek, eye, nose
         f'<ellipse cx="44" cy="-60" rx="11" ry="8" fill="{light}" opacity="0.8"/>',
         f'<ellipse cx="44" cy="-73" rx="6" ry="6.4" fill="{light}" opacity="0.7"/>',
         f'<ellipse cx="44.5" cy="-73" rx="4.2" ry="4.8" fill="{eye}"/>'
         f'<circle cx="46" cy="-74.6" r="1.4" fill="#fff"/><circle cx="43.4" cy="-71" r="0.7" fill="#fff" opacity="0.6"/>',
         f'<path d="M57 -64 q2 -2 3 0 q0 2 -1.5 3 q-1.5 -1 -1.5 -3z" fill="#d98a8a"/>',
         f'<path d="M58.5 -61 v3 q-2 2 -4 1" stroke="{shade}" stroke-width="1" fill="none"/>',
         f'<path d="M56 -62 l16 -4 M56 -61 l17 1 M55 -60 l14 5" stroke="{shade}" stroke-width="0.7" opacity="0.8"/>',
         ]
    return f'<g transform="translate({x} {y}) scale({s})">{"".join(b)}</g>'


def _blend(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def conifer(x, y, h, c, snow=None, r=None, parts=None):
    """Narrow spruce with jagged sides. With `parts` (color -> path data), the shapes are
    collected there instead, so a forest is drawn with one path per color."""
    w = h * .36
    n = max(3, int(h / 8))
    left, right = [], []
    for i in range(1, n + 1):
        t = i / n
        yy = y - h + h * t
        ww = w / 2 * t
        jag = r.uniform(.8, 1.15) if r else 1
        right += [f"{_n(x + ww * jag)} {_n(yy)}", f"{_n(x + ww * .55)} {_n(yy - h / n * .25)}"]
        left = [f"{_n(x - ww * .55)} {_n(yy - h / n * .25)}", f"{_n(x - ww * jag)} {_n(yy)}"] + left
    d = f"M{_n(x)} {_n(y - h)} L" + " L".join(right) + f" L{_n(x + w * .08)} {_n(y)} L{_n(x - w * .08)} {_n(y)} L" + " L".join(left) + "Z"
    body, caps = [d], []
    if snow:
        for i in range(n, n + 1):
            t = i / n
            yy = y - h + h * t
            ww = w / 2 * t
            caps.append(f"M{_n(x - ww * .9)} {_n(yy - 1)}Q{_n(x)} {_n(yy - h / n * 1.2)} {_n(x + ww * .9)} {_n(yy - 1)}Q{_n(x)} {_n(yy - h / n * .5)} {_n(x - ww * .9)} {_n(yy - 1)}Z")
        caps.append(f"M{_n(x)} {_n(y - h)}l{_n(w * .12)} {_n(h * .14)}h{_n(-w * .24)}z")
    if parts is not None:
        parts.setdefault(c, []).extend(body)
        if caps:
            parts.setdefault(snow, []).extend(caps)
        return ""
    s = f'<path d="{d}" fill="{c}"/>'
    if caps:
        s += f'<path d="{"".join(caps)}" fill="{snow}"/>'
    return s


def treeline(yfn, x0, x1, cols, seed, hmin=10, hmax=22, kind="broad", conifer_share=0.0,
             accent=None, accent_share=0.0, haze=None, haze_t=0.0, snow=None, lit=None, hi_t=0.25):
    """Distant forest edge: dense overlapping crowns (no lollipops), lit from the top-left."""
    r = random.Random(seed)
    if haze:
        cols = [_blend(c, haze, haze_t) for c in cols]
        if accent:
            accent = [_blend(c, haze, haze_t) for c in accent]
        if lit:
            lit = _blend(lit, haze, haze_t)
    dark = cols[0]
    out_back, out, firs = [], [], {}
    # base band so the forest reads as a continuous mass
    pts = []
    x = x0
    while x <= x1:
        pts.append((x, yfn(x)))
        x += 8
    band = "M" + " L".join(f"{_n(px)} {_n(py - hmin * .45)}" for px, py in pts) + \
           " L" + " L".join(f"{_n(px)} {_n(py + 3)}" for px, py in reversed(pts)) + "Z"
    out_back.append(f'<path d="{band}" fill="{dark}"/>')
    x = x0
    while x <= x1:
        y = yfn(x) + 2
        h = r.uniform(hmin, hmax)
        if kind == "conifer" or r.random() < conifer_share:
            c = r.choice(cols)
            conifer(x, y, h * 1.25, c, snow, r, firs)
            x += r.uniform(5, 9)
            continue
        palette = accent if (accent and r.random() < accent_share) else cols
        base = r.choice(palette)
        w = h * r.uniform(.7, 1.0)
        blobs = []
        for _ in range(r.randint(4, 6)):
            bx = x + r.uniform(-w * .45, w * .45)
            by = y - h * r.uniform(.35, .75)
            br = w * r.uniform(.25, .38)
            blobs.append((bx, by, br))
        out.append("".join(f'<circle cx="{_n(bx)}" cy="{_n(by)}" r="{_n(br)}" fill="{base}"/>' for bx, by, br in blobs))
        # lit top-left and shaded bottom-right
        hi = lit or _blend(base, "#ffffff", hi_t)
        sh = _blend(base, "#000000", .25)
        bx, by, br = min(blobs, key=lambda b: b[1])
        out.append(f'<circle cx="{_n(bx - br * .3)}" cy="{_n(by - br * .25)}" r="{_n(br * .55)}" fill="{hi}" opacity="0.55"/>')
        out.append(f'<path d="M{_n(x - w * .45)} {_n(y - h * .25)} Q{_n(x)} {_n(y - h * .05)} {_n(x + w * .5)} {_n(y - h * .35)} L{_n(x + w * .5)} {_n(y)} L{_n(x - w * .45)} {_n(y)}Z" fill="{sh}" opacity="0.35"/>')
        x += w * r.uniform(.45, .7)
    fir_svg = "".join(f'<path d="{"".join(d)}" fill="{c}"/>' for c, d in firs.items() if c != snow)
    if snow and snow in firs:
        fir_svg += f'<path d="{"".join(firs[snow])}" fill="{snow}"/>'
    return "".join(out_back) + fir_svg + "".join(out)


# ----------------------------------------------------------------------------- spring
def spring(dark: bool, easter: bool = False) -> str:
    k = "d" if dark else "l"
    pid = ("e" if easter else "s") + k
    if dark:
        far, mid, near, near_hi = "#1d3a3a", "#21412f", "#284d31", "#2f5a38"
        trunk, bark = "#4a3226", "#5c4030"
        blossoms = ["#b0607f", "#c97a98", "#9a4f6d", "#d895af"]
        tulips = ["#a8434b", "#c4973a", "#b5708f", "#d8d2dc", "#7f58a8"]
        grassc = ["#3b6a3e", "#2f5734", "#467a46"]
    else:
        far, mid, near, near_hi = "#b9d9cf", "#a3d394", "#7fbe69", "#95cc7c"
        trunk, bark = "#6e4a36", "#8a5e44"
        blossoms = ["#f8cddc", "#f3a9c3", "#ec8db1", "#fde6ee"]
        tulips = ["#e5484f", "#f6b731", "#f589b4", "#ffffff", "#a56ad6"]
        grassc = ["#5fa34d", "#4c8f3e", "#79b85e"]
    if easter:
        blossoms = ["#ffe7a3", "#fff3c9", "#f9d46b", "#ffffff"] if not dark else ["#c9ad5a", "#a8914d", "#d9c27a", "#bfb39a"]
    p = []
    if dark:
        p.append(stars(70, 11, "#ffffff", 260))
        p.append(moon(560, 70, 22, "#f6ecc8", "#f6ecc8"))
    else:
        p.append(cloud(110, 70, 1.0, "#ffffff", .9, 40, 70))
        p.append(cloud(330, 40, .7, "#ffffff", .8, -30, 80))
        p.append(cloud(640, 60, .8, "#ffffff", .85, -25, 65))
    # hills
    p.append(f'<path d="{ridge(300, 18, 6, 3)}" fill="{far}"/>')
    mid_line = (330, 16, 5, 4)
    p.append(f'<path d="{ridge(*mid_line)}" fill="{mid}"/>')
    sky = "#d8ecf2" if not dark else "#0f1d2a"
    greens = ["#5f9a52", "#6fa95e", "#7cb468", "#86bb70"] if not dark else ["#1d3a26", "#22432c", "#284c31", "#2c5235"]
    acc = (["#f2b8cc", "#f6c9d7", "#ffffff"] if not easter else ["#fff2b8", "#ffffff", "#f6e08a"]) if not dark else (["#8a4f68", "#9a5c76"] if not easter else ["#8f8450", "#7d7a5a"])
    p.append(treeline(lambda x: ridge_y(*mid_line, x), -10, 330, greens, 6, 16, 30, accent=acc, accent_share=.22,
                      haze=sky, haze_t=.35, conifer_share=.08, hi_t=.25 if not dark else .08))
    p.append(treeline(lambda x: ridge_y(*mid_line, x) + 4, 640, 730, greens, 7, 18, 32, accent=acc, accent_share=.2,
                      haze=sky, haze_t=.3, hi_t=.25 if not dark else .08))
    p.append(f'<path d="{ridge(378, 12, 5, 9)}" fill="{near}"/>')
    p.append(f'<path d="{ridge(392, 10, 6, 10)}" fill="{near_hi}" opacity="0.6"/>')
    # path through the meadow
    p.append(f'<path d="M300 480 C330 440 380 410 470 392 L500 392 C440 414 400 446 390 480Z" fill="{"#d9c9a0" if not dark else "#4a4535"}" opacity="0.8"/>')
    if not easter:
        # cherry tree
        cols = ([blossoms[2], "#d9789d", blossoms[1], blossoms[0], "#fff4f8"] if not dark
                else ["#6e3a52", "#8c4a68", blossoms[0], blossoms[1], blossoms[3]])
        p.append(tree(604, 404, 250, trunk, bark, cols, 21, depth=6, leaves_per=16, leaf_rx=(3.2, 5.2), spread=.95, trunk=.26, clump=23))
        # falling petals
        r = random.Random(31)
        petal = f'<ellipse cx="0" cy="0" rx="4" ry="2.4" fill="{blossoms[1]}"/>'
        p.append("".join(falling(petal, r.uniform(440, 720), r.uniform(-160, -40), r.uniform(9, 14), r.uniform(0, 14))
                         for _ in range(14)))
    # tulips / daffodils
    r = random.Random(41)
    fl = []
    for _ in range(46):
        x, y = r.uniform(0, W), r.uniform(408, 474)
        if 300 < x < 470 and y < 440:
            continue
        s = .6 + (y - 400) / 90
        c = r.choice(tulips)
        stem = "#3f8a3a" if not dark else "#2e5a30"
        fl.append(f'<path d="M{f(x)} {f(y)} v{f(-14 * s)}" stroke="{stem}" stroke-width="{f(1.6 * s)}"/>'
                  f'<path d="M{f(x)} {f(y - 3 * s)} q{f(-6 * s)} {f(-4 * s)} {f(-5 * s)} {f(-11 * s)} q{f(4 * s)} {f(3 * s)} {f(5 * s)} {f(9 * s)}Z" fill="{stem}"/>')
        if easter and r.random() < .6:
            yc = y - 16 * s
            pts6 = " ".join(f"{f(x + math.cos(a) * (6 if k % 2 == 0 else 2.2) * s)},{f(yc + math.sin(a) * (6 if k % 2 == 0 else 2.2) * s)}"
                            for k, a in enumerate(i * math.pi / 6 for i in range(12)))
            petals = f'<polygon points="{pts6}" fill="{"#fff6c2" if not dark else "#cfc48a"}" stroke="{"#fff6c2" if not dark else "#cfc48a"}" stroke-width="{f(1.4 * s)}" stroke-linejoin="round"/>'
            fl.append(petals + f'<circle cx="{f(x)}" cy="{f(yc)}" r="{f(2.2 * s)}" fill="{"#f2a516" if not dark else "#c4882a"}"/>')
        else:
            fl.append(f'<path d="M{f(x - 4 * s)} {f(y - 20 * s)} l{f(2 * s)} {f(3 * s)} l{f(2 * s)} {f(-3 * s)} l{f(2 * s)} {f(3 * s)} l{f(2 * s)} {f(-3 * s)} '
                      f'v{f(4 * s)} q{f(-4 * s)} {f(6 * s)} {f(-8 * s)} 0Z" fill="{c}"/>')
    p.append(grass(43, 400, 480, 160, grassc))
    p.append('<g stroke-linecap="round">' + "".join(fl) + "</g>")
    # butterflies / fireflies
    if dark:
        r = random.Random(51)
        ff = []
        for _ in range(16):
            x, y = r.uniform(300, 720), r.uniform(280, 440)
            ff.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{f(r.uniform(-14, 14))} {f(r.uniform(-10, 10))};0 0" '
                      f'dur="{f(r.uniform(4, 7))}s" repeatCount="indefinite"/>'
                      f'<circle cx="{f(x)}" cy="{f(y)}" r="5" fill="#e8f58a" opacity="0.18">{twinkle(r.uniform(1.5, 3), r.uniform(0, 3), .05)}</circle>'
                      f'<circle cx="{f(x)}" cy="{f(y)}" r="1.6" fill="#f2ff9e">{twinkle(r.uniform(1.5, 3), r.uniform(0, 3), .1)}</circle></g>')
        p.append("".join(ff))
    elif not easter:
        for (x, y, c, dur) in [(470, 300, "#f6a623", 9), (380, 340, "#6aa7e8", 11)]:
            p.append(f'<g transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" values="{x} {y};{x - 40} {y - 30};{x + 20} {y - 50};{x} {y}" dur="{dur}s" repeatCount="indefinite"/>'
                     f'<ellipse cx="-4" cy="0" rx="6" ry="4" fill="{c}"><animate attributeName="rx" values="6;1.5;6" dur="0.35s" repeatCount="indefinite"/><animate attributeName="cx" values="-4;-1;-4" dur="0.35s" repeatCount="indefinite"/></ellipse>'
                     f'<ellipse cx="4" cy="0" rx="6" ry="4" fill="{c}"><animate attributeName="rx" values="6;1.5;6" dur="0.35s" repeatCount="indefinite"/><animate attributeName="cx" values="4;1;4" dur="0.35s" repeatCount="indefinite"/></ellipse>'
                     f'<rect x="-0.8" y="-4" width="1.6" height="8" rx="0.8" fill="#3a2a20"/></g>')
    if easter:
        p.append(easter_layer(dark))
    return svg("".join(p))


def egg(cx, cy, rx, ry, base, deco, kind, rot=0) -> str:
    cid = f"egg{int(cx)}{int(cy)}"
    d = ""
    if kind == "zigzag":
        pts = " ".join(f"{f(cx - rx + i * rx / 3)},{f(cy + (-3 if i % 2 else 3))}" for i in range(7))
        d = f'<polyline points="{pts}" fill="none" stroke="{deco}" stroke-width="2.4"/>'
        d += f'<path d="M{f(cx - rx)} {f(cy - ry * .45)} h{f(2 * rx)} M{f(cx - rx)} {f(cy + ry * .45)} h{f(2 * rx)}" stroke="{deco}" stroke-width="1.6"/>'
    elif kind == "dots":
        d = "".join(f'<circle cx="{f(cx + dx * rx)}" cy="{f(cy + dy * ry)}" r="{f(rx * .16)}" fill="{deco}"/>'
                    for dx, dy in [(-.4, -.35), (.35, -.25), (0, .05), (-.45, .35), (.4, .4), (0, -.65)])
    else:
        d = (f'<path d="M{f(cx - rx)} {f(cy - ry * .15)} h{f(2 * rx)}" stroke="{deco}" stroke-width="{f(ry * .22)}"/>'
             f'<path d="M{f(cx - rx)} {f(cy + ry * .3)} h{f(2 * rx)}" stroke="#ffffff" stroke-width="1.6" opacity="0.8"/>')
    return (f'<g transform="rotate({rot} {f(cx)} {f(cy + ry)})"><clipPath id="{cid}"><ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{rx}" ry="{ry}"/></clipPath>'
            f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{rx}" ry="{ry}" fill="{base}"/><g clip-path="url(#{cid})">{d}'
            f'<ellipse cx="{f(cx + rx * .35)}" cy="{f(cy + ry * .2)}" rx="{f(rx * .9)}" ry="{ry}" fill="#000" opacity="0.08"/></g>'
            f'<ellipse cx="{f(cx - rx * .35)}" cy="{f(cy - ry * .45)}" rx="{f(rx * .22)}" ry="{f(ry * .18)}" fill="#fff" opacity="0.5"/></g>')


def easter_layer(dark: bool) -> str:
    fur, inner = ("#d8d0e3", "#b98a9c") if dark else ("#f6f1ea", "#f2b8c6")
    shade = "#b5aac4" if dark else "#e3d8cb"
    eggs = (["#c9799c", "#6f9fcf", "#d8ad4c", "#9a7fc9", "#7dbb9a"] if dark
            else ["#f39bbf", "#7fb7ea", "#f6c652", "#b99be3", "#8fd3ad"])
    p = []
    p.append(bunny(604, 400, 1.0, dark, 'd' if dark else 'l'))
    # basket with eggs
    bx, by = 470, 412
    p.append(f'<ellipse cx="{bx}" cy="{by + 26}" rx="48" ry="6" fill="#000" opacity="0.12"/>')
    p.append(f'<path d="M{bx - 40} {by - 10} q40 -70 80 0" stroke="{"#7a5634" if dark else "#a8763f"}" stroke-width="5" fill="none"/>')
    p.append(egg(bx - 20, by - 14, 11, 14, eggs[0], "#ffffff", "zigzag", -12) + egg(bx + 2, by - 18, 11, 14, eggs[1], "#ffffff", "dots")
             + egg(bx + 22, by - 13, 11, 14, eggs[2], "#ffffff", "band", 12))
    wick = "#8a6038" if dark else "#c08a4c"
    wick2 = "#6e4b2c" if dark else "#a8763f"
    rows = "".join(f'<path d="M{bx - 42 + i * 2} {by - 4 + i * 9} h{84 - i * 4}" stroke="{wick2}" stroke-width="1.4"/>' for i in range(3))
    p.append(f'<path d="M{bx - 44} {by - 6} h88 l-8 34 h-72z" fill="{wick}"/>{rows}'
             + "".join(f'<path d="M{bx - 36 + i * 12} {by - 6} l2 34" stroke="{wick2}" stroke-width="1.2"/>' for i in range(7)))
    # eggs hidden in the grass
    for (x, y, c, k, rot, dl) in [(150, 446, 3, "dots", -10, 0), (240, 462, 4, "zigzag", 8, 1), (680, 440, 0, "band", -6, 2),
                                  (530, 458, 1, "zigzag", 10, .6), (60, 430, 2, "band", 4, 1.4)]:
        p.append(f'<g><animateTransform attributeName="transform" type="rotate" values="0 {x} {y + 14};-7 {x} {y + 14};0 {x} {y + 14};7 {x} {y + 14};0 {x} {y + 14}" '
                 f'dur="3s" begin="-{dl}s" repeatCount="indefinite"/>{egg(x, y, 10, 13, eggs[c], "#ffffff", k, rot)}</g>')
    # flying bells
    bell, ribbon = ("#d9b04a", "#c9799c") if dark else ("#e2b33c", "#e85d8a")
    for (x, y, s, dl) in [(470, 60, 1, 0), (530, 96, .75, 1.5)]:
        p.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="3.5s" begin="-{dl}s" repeatCount="indefinite"/>'
                 f'<g transform="translate({x} {y}) scale({s}) rotate(-14)">'
                 f'<path d="M-16 14 c0 -26 4 -34 16 -34 c12 0 16 8 16 34 l4 6 h-40z" fill="{bell}"/>'
                 f'<path d="M-10 4 c0 -14 3 -18 6 -20" stroke="#fff" stroke-width="2.5" fill="none" opacity="0.5"/>'
                 f'<circle cx="0" cy="22" r="4" fill="{bell}"/><path d="M-20 18 h40" stroke="#000" stroke-opacity="0.12" stroke-width="2"/>'
                 f'<path d="M0 -20 c-10 -12 -22 -6 -16 2 c4 6 12 0 16 -2 c4 2 12 8 16 2 c6 -8 -6 -14 -16 -2z" fill="{ribbon}"/>'
                 f'<path d="M-2 -18 q-8 14 -22 14 M2 -18 q8 14 22 18" stroke="{ribbon}" stroke-width="3" fill="none"/></g></g>')
    return "".join(p)


# ----------------------------------------------------------------------------- summer
def summer(dark: bool) -> str:
    k = "d" if dark else "l"
    defs = []
    p = []
    if dark:
        defs.append(lin("sea" + k, [(0, "#1f4a70"), (1, "#0f2a45")]))
        defs.append(lin("sand" + k, [(0, "#6e5d45"), (1, "#54452f")]))
        p.append(stars(80, 61, "#ffffff", 280))
        p.append(moon(600, 86, 26, "#f7eccb", "#f7eccb"))
        head, head2 = "#203248", "#2a4058"
    else:
        defs.append(lin("sea" + k, [(0, "#4fb6df"), (1, "#2a7fb8")]))
        defs.append(lin("sand" + k, [(0, "#f6dfaf"), (1, "#e8c588")]))
        defs.append(rad("sun" + k, [(0, "#fff6c9", 1), (.35, "#ffd65c", .9), (1, "#ffb43c", 0)]))
        p.append(f'<circle cx="600" cy="92" r="110" fill="url(#sun{k})"/>')
        p.append(f'<g><animateTransform attributeName="transform" type="rotate" values="0 600 92;360 600 92" dur="80s" repeatCount="indefinite"/>'
                 + "".join(f'<path d="M600 {92 - 50} l4 -16 l-8 0z" transform="rotate({a} 600 92)" fill="#ffc94a" opacity="0.7"/>' for a in range(0, 360, 30)) + "</g>")
        p.append('<circle cx="600" cy="92" r="34" fill="#fff3b8"/>')
        p.append(cloud(150, 60, .8, "#ffffff", .9, 30, 70) + cloud(380, 36, .6, "#ffffff", .85, -20, 80))
        head, head2 = "#7fa596", "#9cbfae"
    # headland with lighthouse
    p.append(f'<path d="M420 302 C470 270 520 262 560 266 C620 272 660 250 720 246 V304 H420Z" fill="{head}"/>')
    p.append(f'<path d="M440 302 C490 284 540 280 590 288 C640 294 680 280 720 280 V304 H440Z" fill="{head2}" opacity="0.7"/>')
    lx, ly = 690, 250
    p.append(f'<path d="M{lx - 7} {ly} l2 -40 h10 l2 40z" fill="{"#d9d2c7" if dark else "#ffffff"}"/>'
             f'<path d="M{lx - 6} {ly - 12} h12 v6 h-12z M{lx - 5} {ly - 28} h10 v6 h-10z" fill="#d64545"/>'
             f'<rect x="{lx - 6}" y="{ly - 48}" width="12" height="8" fill="{"#ffe28a" if dark else "#9cc9e0"}"/>'
             f'<path d="M{lx - 8} {ly - 48} l8 -8 l8 8z" fill="#c03a3a"/>')
    if dark:
        p.append(f'<g><animateTransform attributeName="transform" type="rotate" values="20 {lx} {ly - 44};-30 {lx} {ly - 44};20 {lx} {ly - 44}" dur="6s" repeatCount="indefinite"/>'
                 f'<path d="M{lx} {ly - 44} L{lx - 260} {ly - 74} L{lx - 260} {ly - 20}Z" fill="#ffe28a" opacity="0.14"/></g>')
    # sea
    p.append(f'<rect x="0" y="300" width="720" height="110" fill="url(#sea{k})"/>')
    r = random.Random(71)
    sh = ['<g stroke="#ffffff" stroke-linecap="round">']
    for _ in range(40):
        x, y = r.uniform(0, 720), r.uniform(306, 400)
        sh.append(f'<path d="M{f(x)} {f(y)} h{f(r.uniform(6, 18))}" stroke-width="1.2" opacity="0.5">{twinkle(r.uniform(2, 4), r.uniform(0, 4), .05)}</path>')
    sh.append("</g>")
    p.append("".join(sh))
    # reflection of sun / moon
    rc = "#fff3b8" if not dark else "#f7eccb"
    p.append("".join(f'<ellipse cx="600" cy="{306 + i * 9}" rx="{f(22 - i * 1.4 + (i % 2) * 6)}" ry="1.6" fill="{rc}" opacity="{f(.7 - i * .05)}">{twinkle(1.8, i * .3, .3)}</ellipse>' for i in range(10)))
    # sailboats
    hull, sail, sail2 = ("#d9e2ea", "#e7e1d3", "#c96a45") if dark else ("#ffffff", "#ffffff", "#ef7b45")
    p.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 3;0 0" dur="4s" repeatCount="indefinite"/>'
             f'<animateTransform attributeName="transform" type="rotate" values="-2 500 352;2 500 352;-2 500 352" dur="5s" additive="sum" repeatCount="indefinite"/>'
             f'<path d="M460 344 h84 l-12 16 h-60z" fill="{hull}"/><path d="M460 344 h84 l-2 3 h-80z" fill="#1f5f8a"/>'
             f'<path d="M500 342 V262" stroke="#6b5a48" stroke-width="2"/>'
             f'<path d="M502 266 L540 338 H502z" fill="{sail}"/><path d="M498 270 L468 338 H498z" fill="{sail2}"/>'
             f'<path d="M500 262 l12 4 l-12 4z" fill="#d64545"/></g>')
    p.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;-20 0;0 0" dur="30s" repeatCount="indefinite"/>'
             f'<path d="M330 318 h24 l-4 5 h-16z" fill="{hull}" opacity="0.8"/><path d="M342 316 V296 L352 316z" fill="{sail}" opacity="0.8"/></g>')
    # beach
    p.append(f'<path d="M0 404 C150 392 300 410 450 400 C560 393 640 404 720 398 V480 H0Z" fill="url(#sand{k})"/>')
    p.append(f'<path d="M0 404 C150 392 300 410 450 400 C560 393 640 404 720 398" stroke="#ffffff" stroke-width="3" fill="none" opacity="0.8">'
             f'<animate attributeName="opacity" values="0.8;0.3;0.8" dur="4s" repeatCount="indefinite"/></path>')
    r = random.Random(73)
    p.append("".join(f'<circle cx="{f(r.uniform(0, 720))}" cy="{f(r.uniform(414, 476))}" r="{f(r.uniform(.6, 1.4))}" fill="#000" opacity="0.10"/>' for _ in range(90)))
    # parasol, towel, ball
    stripes = ["#e8505b", "#ffffff"] if not dark else ["#a8434b", "#d8d2c8"]
    p.append('<ellipse cx="150" cy="458" rx="64" ry="7" fill="#000" opacity="0.12"/>')
    p.append(f'<path d="M110 462 l60 -12 l14 16 l-60 12z" fill="{"#3aa0d8" if not dark else "#2b6f99"}"/>'
             f'<path d="M120 460 l60 -12 M126 468 l60 -12" stroke="#ffffff" stroke-width="3" opacity="0.8"/>')
    p.append('<path d="M166 462 L150 360" stroke="#7a5a3a" stroke-width="3"/>')
    can = []
    xs = [86 + i * 128 / 6 for i in range(7)]
    for i in range(6):
        x0, x1 = xs[i], xs[i + 1]
        y0 = 392 - 10 * math.sin(math.pi * i / 6) * 0
        can.append(f'<path d="M150 356 L{f(x0)} 394 Q{f((x0 + x1) / 2)} 402 {f(x1)} 394Z" fill="{stripes[i % 2]}"/>')
    can.append('<path d="M150 356 C110 360 90 376 86 394 L214 394 C210 376 190 360 150 356Z" fill="#000" opacity="0.06"/>')
    can.append('<circle cx="150" cy="355" r="3" fill="#7a5a3a"/>')
    p.append(f'<g transform="rotate(-10 150 394)">{"".join(can)}</g>')
    p.append(f'<circle cx="236" cy="452" r="11" fill="#ffffff"/><path d="M225 452 a11 11 0 0 1 22 0z" fill="#f6b731"/>'
             f'<path d="M236 441 a11 11 0 0 1 0 22 a5 11 0 0 1 0 -22z" fill="#3aa0d8"/>')
    # palm tree
    trunk = "#8a6a45" if not dark else "#5b4632"
    seg = "".join(f'<path d="M{f(650 - i * 1.6)} {f(470 - i * 14)} q6 -2 12 0" stroke="{"#6b5134" if not dark else "#463624"}" stroke-width="2" fill="none"/>' for i in range(11))
    p.append(f'<path d="M644 472 C640 420 640 360 660 316 L668 318 C652 360 654 420 660 472Z" fill="{trunk}"/>{seg}')
    leaf = "#3f9a52" if not dark else "#2b5f3a"
    leaf2 = "#2f7d41" if not dark else "#214a2d"
    fr = []
    for i, (dx, dy, c) in enumerate([(-70, 10, leaf), (-60, -30, leaf2), (-20, -50, leaf), (40, -40, leaf2), (70, 0, leaf), (50, 30, leaf2), (-40, 36, leaf2)]):
        fr.append(f'<path d="M664 316 Q{664 + dx * .5} {316 + dy - 26} {664 + dx} {316 + dy} Q{664 + dx * .55} {316 + dy * .6 - 6} 664 320Z" fill="{c}"/>')
    p.append(f'<g><animateTransform attributeName="transform" type="rotate" values="-2 664 316;2 664 316;-2 664 316" dur="6s" repeatCount="indefinite"/>{"".join(fr)}'
             f'<circle cx="660" cy="322" r="5" fill="#6b4a2a"/><circle cx="668" cy="324" r="5" fill="#5a3d22"/></g>')
    # seagulls
    if not dark:
        for (x, y, dur) in [(420, 130, 26), (480, 160, 32)]:
            p.append(f'<g transform="translate({x} {y})"><animateTransform attributeName="transform" type="translate" values="{x} {y};{x - 120} {y + 10};{x} {y}" dur="{dur}s" repeatCount="indefinite"/>'
                     f'<path d="M-10 0 q5 -6 10 0 q5 -6 10 0" stroke="#55606b" stroke-width="2" fill="none" stroke-linecap="round">'
                     f'<animate attributeName="d" values="M-10 0 q5 -6 10 0 q5 -6 10 0;M-10 -3 q5 2 10 3 q5 -1 10 -3;M-10 0 q5 -6 10 0 q5 -6 10 0" dur="0.8s" repeatCount="indefinite"/></path></g>')
    return svg("".join(p), "".join(defs))


# ----------------------------------------------------------------------------- autumn
def autumn(dark: bool) -> str:
    leaves = ["#d9622b", "#e9a23b", "#b8432a", "#f0c050", "#9c3a1e"] if not dark else ["#a8502a", "#b88a3a", "#86361f", "#c9a24a", "#6e2c18"]
    p = []
    if dark:
        p.append(stars(50, 81, "#ffe9c9", 220))
        p.append(moon(560, 80, 30, "#f4c27a", "#f4b46a"))
        far, far2, field, field2 = "#3a2a3a", "#4a3036", "#4a3524", "#5a4029"
        bird = "#c9b6a6"
    else:
        p.append(cloud(140, 60, .9, "#fff7ec", .85, 30, 70) + cloud(420, 44, .7, "#fff7ec", .75, -24, 80))
        far, far2, field, field2 = "#d9b892", "#c99669", "#c79a55", "#d6ad66"
        bird = "#6a5040"
    p.append(f'<path d="{ridge(296, 20, 5, 82)}" fill="{far}"/>')
    # forest band
    line = (332, 14, 6, 84)
    p.append(f'<path d="{ridge(*line)}" fill="{far2}"/>')
    sky = "#f4e2c8" if not dark else "#2a1d30"
    fall = ["#b5521f", "#c96a24", "#d98a2c", "#a03c1c", "#7c7a34"] if not dark else ["#6e3418", "#7c4420", "#8a5a28", "#5e2a16", "#4a4a26"]
    gold = ["#e8b13a", "#f0c450"] if not dark else ["#9a7a32", "#a88a3a"]
    p.append(treeline(lambda x: ridge_y(*line, x), -10, 730, fall, 85, 16, 30, accent=gold, accent_share=.25,
                      haze=sky, haze_t=.3, conifer_share=.12, hi_t=.25 if not dark else .08))
    p.append(f'<path d="{ridge(380, 10, 5, 86)}" fill="{field}"/>')
    p.append(f'<path d="{ridge(398, 8, 6, 87)}" fill="{field2}" opacity="0.7"/>')
    # big tree
    trunk = "#5e3b24" if not dark else "#3e2718"
    cols = (["#7a2a14", "#a8361c", "#d9622b", "#eea23a", "#f7cf62"] if not dark
            else ["#401a10", "#6e2c18", "#a8502a", "#b88a3a", "#cfa24a"])
    p.append(tree(606, 406, 250, trunk, "#8a6040" if not dark else "#5a3e2a", cols, 88, depth=6, leaves_per=16, leaf_rx=(3.6, 5.8), spread=1.0, trunk=.26, clump=24))
    # leaves on the ground
    r = random.Random(89)
    p.append("".join(f'<ellipse cx="{f(r.uniform(0, 720))}" cy="{f(r.uniform(404, 476))}" rx="{f(r.uniform(3, 6))}" ry="{f(r.uniform(1.4, 2.6))}" '
                     f'transform="rotate({f(r.uniform(-40, 40))} 0 0)" fill="{r.choice(leaves)}" opacity="0.9"/>' for _ in range(0)))
    gl = {c: [] for c in leaves}
    for _ in range(110):
        x, y = r.uniform(0, 720), r.uniform(404, 478)
        ln, ang = r.uniform(5, 9), math.radians(r.uniform(-40, 40))
        gl[r.choice(leaves)].append(f"M{round(x)} {round(y)}l{round(math.cos(ang) * ln)} {round(math.sin(ang) * ln)}")
    p.append("".join(f'<path d="{"".join(d)}" stroke="{c}" stroke-width="3.6" stroke-linecap="round"/>' for c, d in gl.items() if d))
    p.append('<path d="M520 410 q80 -18 170 2 q-80 14 -170 -2z" fill="' + leaves[1] + '" opacity="0.8"/>')
    # pumpkins
    pk, pk2 = ("#e8792b", "#c95f1c") if not dark else ("#c96a2a", "#a2521c")
    for (x, y, s) in [(520, 420, 1), (552, 428, .75), (110, 448, .9)]:
        glow = ""
        if dark and s == 1:
            glow = (f'<path d="M{x - 9} {y - 4} l4 -5 l4 5z M{x + 1} {y - 4} l4 -5 l4 5z M{x - 10} {y + 5} q10 7 20 0 l-4 -2 l-3 3 l-3 -3 l-3 3 l-3 -3z" fill="#ffd76a">{twinkle(1.2, 0, .6)}</path>'
                    f'<circle cx="{x}" cy="{y}" r="34" fill="#ffb84a" opacity="0.12"/>')
        p.append(f'<g transform="translate({x} {y}) scale({s}) translate({-x} {-y})">'
                 f'<ellipse cx="{x}" cy="{y + 14}" rx="22" ry="3" fill="#000" opacity="0.15"/>'
                 f'<ellipse cx="{x - 9}" cy="{y}" rx="10" ry="14" fill="{pk2}"/><ellipse cx="{x + 9}" cy="{y}" rx="10" ry="14" fill="{pk2}"/>'
                 f'<ellipse cx="{x}" cy="{y}" rx="11" ry="15" fill="{pk}"/>'
                 f'<path d="M{x} {y - 14} q2 -8 6 -9" stroke="#4e6b2a" stroke-width="3" fill="none" stroke-linecap="round"/>'
                 f'<ellipse cx="{x - 4}" cy="{y - 6}" rx="3" ry="5" fill="#fff" opacity="0.2"/>{glow}</g>')
    # fence
    wood = "#8a5a33" if not dark else "#5a3a22"
    p.append(f'<g fill="{wood}">' + "".join(f'<path d="M{20 + i * 34} 470 v-46 l5 -6 l5 6 v46z"/>' for i in range(7)) +
             '<rect x="14" y="432" width="230" height="5" rx="2"/><rect x="14" y="452" width="230" height="5" rx="2"/></g>')
    # falling leaves
    r = random.Random(91)
    shape = lambda c: f'<path d="M0 -7 C5 -4 6 3 0 8 C-6 3 -5 -4 0 -7Z" fill="{c}"/><path d="M0 -6 V8" stroke="#000" stroke-opacity="0.2" stroke-width="0.8"/>'
    p.append("".join(falling(shape(r.choice(leaves)), r.uniform(440, 740), r.uniform(-180, -40), r.uniform(10, 16), r.uniform(0, 16)) for _ in range(16)))
    # leaves blown along the ground by gusts
    r = random.Random(93)
    gust = []
    for i in range(12):
        y = r.uniform(410, 470)
        x0 = r.uniform(-60, 200)
        hops = 5
        vals = ";".join(f"{f(x0 + k * 130)} {f(y - (12 if k % 2 else 0) - r.uniform(0, 6))}" for k in range(hops + 1))
        dur = r.uniform(7, 11)
        gust.append(f'<g transform="translate({vals.split(";")[2]})"><animateTransform attributeName="transform" type="translate" values="{vals}" dur="{f(dur)}s" begin="-{f(r.uniform(0, dur))}s" repeatCount="indefinite"/>'
                    f'<g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="{f(r.uniform(1.2, 2.2))}s" repeatCount="indefinite"/>{shape(r.choice(leaves))}</g></g>')
    p.append("".join(gust))
    # migrating birds
    p.append(f'<g transform="translate(430 98)"><animateTransform attributeName="transform" type="translate" values="520 110;300 80" dur="40s" repeatCount="indefinite"/>'
             + "".join(f'<path d="M{dx - 6} {dy} q3 -4 6 0 q3 -4 6 0" stroke="{bird}" stroke-width="1.6" fill="none" stroke-linecap="round">'
                       f'<animate attributeName="d" values="M{dx - 6} {dy} q3 -4 6 0 q3 -4 6 0;M{dx - 6} {dy - 2} q3 2 6 2 q3 0 6 -2;M{dx - 6} {dy} q3 -4 6 0 q3 -4 6 0" dur="0.9s" begin="-{i * .2}s" repeatCount="indefinite"/></path>'
                       for i, (dx, dy) in enumerate([(0, 0), (14, 8), (28, 16), (14, -8), (28, -16)])) + "</g>")
    return svg("".join(p))


# ----------------------------------------------------------------------------- winter
def winter(dark: bool) -> str:
    k = "d" if dark else "l"
    defs = []
    p = []
    if dark:
        defs.append(lin("aur" + k, [(0, "#5cf0b0"), (.5, "#4ac8d8"), (1, "#8a6cf0")], x2=1, y2=0))
        p.append(stars(110, 101, "#ffffff", 300))
        p.append(f'<path d="M0 120 C150 60 300 150 450 90 C560 50 640 110 720 70 L720 130 C640 170 560 110 450 150 C300 210 150 120 0 180Z" fill="url(#aur{k})" opacity="0.22">'
                 f'<animate attributeName="opacity" values="0.12;0.3;0.12" dur="8s" repeatCount="indefinite"/></path>')
        p.append(moon(620, 66, 20, "#eef2fb", "#dfe8ff"))
        mt, mt2, cap, ground, ground2, shadow = "#2e3d55", "#3a4a63", "#c8d4e4", "#cdd8e6", "#b6c4d6", "#9fb0c6"
        pine, pine2 = "#1d3b33", "#24493f"
    else:
        p.append(cloud(160, 70, .9, "#ffffff", .8, 24, 80))
        mt, mt2, cap, ground, ground2, shadow = "#9fb3c8", "#b7c8da", "#ffffff", "#ffffff", "#eef3f9", "#d6e1ee"
        pine, pine2 = "#2f5e4e", "#3b6e5c"
    # mountains
    for (pts, c) in [([(300, 320), (420, 190), (480, 240), (560, 150), (660, 250), (720, 210), (720, 320)], mt2),
                     ([(360, 330), (470, 230), (540, 280), (610, 200), (720, 300), (720, 330)], mt)]:
        p.append(f'<path d="M{" L".join(f"{x} {y}" for x, y in pts)}Z" fill="{c}"/>')
    for (x, y, w) in [(420, 190, 30), (560, 150, 40), (610, 200, 30), (470, 230, 22)]:
        p.append(f'<path d="M{x} {y} l{w} {w * 1.1} l-{w * .3} -{w * .2} l-{w * .35} {w * .3} l-{w * .35} -{w * .3} l-{w * .3} {w * .25}z" fill="{cap}"/>')
    # snow hills + pine forest
    p.append(f'<path d="{ridge(336, 12, 5, 102)}" fill="{ground2}"/>')
    line = (350, 10, 6, 104)
    sky = "#dfe9f3" if not dark else "#16243a"
    far_p = ["#5d7f78", "#668a82"] if not dark else ["#1c3530", "#203a35"]
    near_p = [pine, pine2, "#284f43" if not dark else "#18332b"]
    p.append(treeline(lambda x: ridge_y(336, 12, 5, 102, x) + 2, -10, 730, far_p, 103, 16, 26, kind="conifer", haze=sky, haze_t=.45, snow=cap))
    p.append(f'<path d="{ridge(*line)}" fill="{ground2}"/>')
    p.append(treeline(lambda x: ridge_y(*line, x) + 2, -10, 730, near_p, 106, 20, 34, kind="conifer", haze=sky, haze_t=.15, snow=cap))
    p.append(f'<path d="{ridge(392, 10, 5, 105)}" fill="{ground}"/>')
    p.append(f'<path d="M0 430 C200 412 360 440 520 424 C620 414 680 430 720 424" stroke="{shadow}" stroke-width="10" fill="none" opacity="0.5"/>')
    # cabin
    cx, cy = 540, 398
    wall, roof, win = ("#8a5a36", "#6a3a26", "#ffd56a") if not dark else ("#5a3a24", "#3e2418", "#ffcf5c")
    p.append(f'<ellipse cx="{cx}" cy="{cy + 4}" rx="56" ry="6" fill="#000" opacity="0.10"/>'
             f'<rect x="{cx - 40}" y="{cy - 44}" width="80" height="44" fill="{wall}"/>'
             + "".join(f'<path d="M{cx - 40} {cy - 40 + i * 8} h80" stroke="#000" stroke-opacity="0.15"/>' for i in range(5)) +
             f'<rect x="{cx + 12}" y="{cy - 82}" width="10" height="24" fill="#5a4a40"/>'
             f'<path d="M{cx - 52} {cy - 40} L{cx} {cy - 78} L{cx + 52} {cy - 40}Z" fill="{roof}"/>'
             f'<path d="M{cx - 54} {cy - 38} L{cx} {cy - 80} L{cx + 54} {cy - 38} L{cx + 46} {cy - 36} Q{cx + 30} {cy - 46} {cx + 20} {cy - 40} Q{cx} {cy - 50} {cx - 20} {cy - 42} Q{cx - 36} {cy - 46} {cx - 46} {cy - 36}Z" fill="{cap}"/>'
             f'<rect x="{cx - 30}" y="{cy - 32}" width="18" height="16" fill="{win}"/><path d="M{cx - 21} {cy - 32} v16 M{cx - 30} {cy - 24} h18" stroke="{wall}" stroke-width="2"/>'
             f'<rect x="{cx + 6}" y="{cy - 30}" width="16" height="30" fill="#4a2e1c"/>'
             f'<circle cx="{cx - 21}" cy="{cy - 24}" r="24" fill="{win}" opacity="{0.18 if dark else 0.08}"/>')
    for i in range(4):
        p.append(f'<circle cx="{cx + 17}" cy="{cy - 86}" r="5" fill="{"#e6ecf3" if not dark else "#8a97a8"}">'
                 f'<animate attributeName="cy" values="{cy - 86};{cy - 150}" dur="4s" begin="-{i}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="r" values="4;11" dur="4s" begin="-{i}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0.8;0" dur="4s" begin="-{i}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="cx" values="{cx + 17};{cx + 34}" dur="4s" begin="-{i}s" repeatCount="indefinite"/></circle>')
    # foreground pines
    p.append(pine_tree(650, 410, 70, pine, cap) + pine_tree(694, 418, 52, pine2, cap) + pine_tree(450, 412, 44, pine2, cap))
    # snowman
    sx, sy = 140, 440
    snow = "#ffffff" if not dark else "#d8e2ee"
    p.append(f'<ellipse cx="{sx}" cy="{sy + 18}" rx="30" ry="5" fill="{shadow}" opacity="0.8"/>'
             f'<circle cx="{sx}" cy="{sy}" r="20" fill="{snow}"/><circle cx="{sx + 6}" cy="{sy + 4}" r="16" fill="{shadow}" opacity="0.4"/>'
             f'<circle cx="{sx}" cy="{sy - 28}" r="14" fill="{snow}"/><circle cx="{sx}" cy="{sy - 50}" r="10" fill="{snow}"/>'
             f'<rect x="{sx - 9}" y="{sy - 64}" width="18" height="4" fill="#2b2b33"/><rect x="{sx - 6}" y="{sy - 76}" width="12" height="13" fill="#2b2b33"/>'
             f'<rect x="{sx - 6}" y="{sy - 67}" width="12" height="3" fill="#c8102e"/>'
             f'<circle cx="{sx - 3.5}" cy="{sy - 52}" r="1.4" fill="#2b2b33"/><circle cx="{sx + 3.5}" cy="{sy - 52}" r="1.4" fill="#2b2b33"/>'
             f'<path d="M{sx} {sy - 49} l9 2 l-9 2z" fill="#f08a2b"/>'
             f'<path d="M{sx - 12} {sy - 40} q12 6 24 0 l2 6 q-6 2 -8 12 l-4 -1 q1 -8 0 -10 q-8 0 -14 -3z" fill="#c8102e"/>'
             f'<circle cx="{sx}" cy="{sy - 26}" r="1.8" fill="#2b2b33"/><circle cx="{sx}" cy="{sy - 18}" r="1.8" fill="#2b2b33"/>'
             f'<path d="M{sx - 13} {sy - 30} l-18 -12 M{sx - 25} {sy - 38} l-4 -6 M{sx + 13} {sy - 30} l18 -14 M{sx + 25} {sy - 40} l6 -4" stroke="#6b4a2a" stroke-width="2" stroke-linecap="round"/>')
    # falling snow
    r = random.Random(107)
    flake = lambda rr: f'<circle cx="0" cy="0" r="{f(rr)}" fill="{"#ffffff" if dark else "#a9c3dc"}" opacity="0.9"/>'
    p.append("".join(falling(flake(r.uniform(1.2, 3)), r.uniform(0, 740), r.uniform(-40, 40), r.uniform(10, 18), r.uniform(0, 18), spin=False) for _ in range(46)))
    return svg("".join(p), "".join(defs))


def pine_tree(x, y, h, c, cap) -> str:
    w = h * .55
    s = f'<rect x="{f(x - h * .04)}" y="{f(y - h * .12)}" width="{f(h * .08)}" height="{f(h * .12)}" fill="#4a3426"/>'
    for i, (t, b, ww) in enumerate([(0, .45, .55), (.25, .72, .8), (.5, .92, 1)]):
        top, bot = y - h + h * t, y - h * .1 - h * (1 - b) * .2
        bot = y - h * (1 - b) - h * .05
        s += f'<path d="M{f(x)} {f(top)} L{f(x + w * ww / 2)} {f(bot)} L{f(x - w * ww / 2)} {f(bot)}Z" fill="{c}"/>'
        s += (f'<path d="M{f(x)} {f(top)} L{f(x + w * ww * .22)} {f(top + (bot - top) * .45)} q{f(-w * ww * .1)} {f(-3)} {f(-w * ww * .2)} {f(2)} '
              f'q{f(-w * ww * .1)} {f(-4)} {f(-w * ww * .24)} {f(-2)}Z" fill="{cap}"/>')
    return s


# ----------------------------------------------------------------------------- new year
def newyear(dark: bool) -> str:
    p = []
    cols = ["#ffd34d", "#ff5a8a", "#6fc3ff", "#9df27a", "#c99bff"] if dark else ["#f2b12a", "#e8437a", "#3d8ee8", "#45b35a", "#8b5fd6"]
    if dark:
        p.append(stars(70, 121, "#ffffff", 260))
        b1, b2, b3, win, river = "#1a1840", "#110f2e", "#07061a", "#ffd56a", "#0d0c26"
    else:
        b1, b2, b3, win, river = "#8d84b8", "#6a6198", "#463e72", "#ffe08a", "#5d5690"
    # fireworks
    for i, (x, y, rr, n, dl) in enumerate([(580, 100, 56, 20, 0), (520, 210, 40, 16, 1.1), (670, 200, 44, 16, 2.2), (530, 60, 30, 12, 1.7), (660, 66, 36, 14, .5)]):
        c = cols[i % len(cols)]
        rays = "".join(
            f'<path d="M{f(math.cos(a) * rr * .25)} {f(math.sin(a) * rr * .25)} L{f(math.cos(a) * rr)} {f(math.sin(a) * rr)}" stroke="{c}" stroke-width="2" stroke-linecap="round"/>'
            f'<circle cx="{f(math.cos(a) * rr * 1.08)}" cy="{f(math.sin(a) * rr * 1.08 + 3)}" r="2" fill="{c}"/>'
            for a in [j * 2 * math.pi / n for j in range(n)])
        sparks = "".join(f'<circle cx="{f(math.cos(a) * rr * .6)}" cy="{f(math.sin(a) * rr * .6)}" r="1.4" fill="#ffffff"/>' for a in [j * 2 * math.pi / n + .17 for j in range(n)])
        p.append(f'<g transform="translate({x} {y})">'
                 f'<path d="M0 {420 - y} V0" stroke="{c}" stroke-width="1.5" stroke-dasharray="4 6" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0.8;0;0" keyTimes="0;0.15;0.25;1" dur="3.4s" begin="-{dl}s" repeatCount="indefinite"/></path>'
                 f'<g opacity="{0 if ANIMATED else 1}"><animateTransform attributeName="transform" type="scale" values="0.1;0.1;1;1.1" keyTimes="0;0.25;0.55;1" dur="3.4s" begin="-{dl}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;0;1;0" keyTimes="0;0.25;0.4;1" dur="3.4s" begin="-{dl}s" repeatCount="indefinite"/>{rays}{sparks}</g>'
                 f'<circle r="{rr * 1.3}" fill="{c}" opacity="0"><animate attributeName="opacity" values="0;0;0.18;0" keyTimes="0;0.25;0.35;0.7" dur="3.4s" begin="-{dl}s" repeatCount="indefinite"/></circle></g>')
    # skyline, three layers
    r = random.Random(123)

    def skyline(base, hmin, hmax, wmin, wmax, color, lit, seed):
        rr = random.Random(seed)
        x, out, wins = -10, [], []
        lit_on, lit_dim = [], []
        while x < 730:
            w, h = rr.uniform(wmin, wmax), rr.uniform(hmin, hmax)
            out.append(f'<rect x="{f(x)}" y="{f(base - h)}" width="{f(w)}" height="{f(h + 2)}"/>')
            if rr.random() < .2:
                out.append(f'<path d="M{f(x + w / 2)} {f(base - h - 18)} v18" stroke="{color}" stroke-width="2"/>')
                wins.append(f'<circle cx="{f(x + w / 2)}" cy="{f(base - h - 18)}" r="1.6" fill="#ff4d4d">{twinkle(1.4, rr.uniform(0, 1.4), .1)}</circle>')
            if lit:
                for wy in range(int(base - h + 6), int(base - 6), 9):
                    for wx in range(int(x + 4), int(x + w - 6), 7):
                        if rr.random() < lit:
                            if rr.random() < .15:
                                wins.append(f'<rect x="{wx}" y="{wy}" width="3" height="4" fill="{win}">{twinkle(rr.uniform(2, 6), rr.uniform(0, 6), .2)}</rect>')
                            else:
                                (lit_on if rr.random() < .6 else lit_dim).append(f"M{wx} {wy}h3v4h-3z")
            x += w + rr.uniform(0, 3)
        lights = (f'<path d="{"".join(lit_on)}" fill="{win}"/>' if lit_on else "") + \
            (f'<path d="{"".join(lit_dim)}" fill="{win}" opacity="0.65"/>' if lit_dim else "")
        return f'<g fill="{color}">{"".join(out)}</g>' + lights + "".join(wins)

    p.append(skyline(380, 40, 110, 20, 40, b1, 0, 124))
    p.append(skyline(400, 30, 90, 18, 34, b2, .25, 125))
    # river with reflections
    p.append(f'<rect x="0" y="420" width="720" height="60" fill="{river}"/>')
    p.append(skyline(424, 16, 60, 24, 46, b3, .35, 126))
    rr = random.Random(127)
    p.append("".join(f'<path d="M{f(x)} {f(y)} h{f(rr.uniform(8, 24))}" stroke="{rr.choice(cols + [win, win])}" stroke-width="1.6" stroke-linecap="round" opacity="0.6">{twinkle(rr.uniform(1.5, 3), rr.uniform(0, 3), .1)}</path>'
                     for x, y in [(rr.uniform(0, 720), rr.uniform(432, 476)) for _ in range(40)]))
    # confetti
    shapes = lambda c: f'<rect x="-2.5" y="-4" width="5" height="8" rx="1" fill="{c}"/>'
    p.append("".join(falling(shapes(r.choice(cols)), r.uniform(380, 740), r.uniform(-60, 20), r.uniform(7, 11), r.uniform(0, 11)) for _ in range(22)))
    return svg("".join(p))


# ----------------------------------------------------------------------------- birthday
def birthday(dark: bool) -> str:
    k = "d" if dark else "l"
    cols = ["#e8437a", "#f2b12a", "#3d8ee8", "#45b35a", "#8b5fd6", "#f07a3a"] if not dark else ["#ff6f9c", "#ffc94e", "#6fb6ff", "#6fd08a", "#b896ff", "#ff9a5a"]
    p, defs = [], []
    if dark:
        p.append(stars(40, 141, "#ffffff", 200))
    else:
        p.append(cloud(150, 60, .8, "#ffffff", .8, 30, 70))
    # floor / table edge
    p.append(f'<path d="M0 404 C200 396 500 410 720 400 V480 H0Z" fill="{"#efd9c4" if not dark else "#2e2440"}"/>')
    p.append(f'<path d="M0 412 C200 404 500 418 720 408" stroke="{"#e2c6ac" if not dark else "#3a2f52"}" stroke-width="3" fill="none"/>')
    # bunting garlands
    for gi, (y0, sag, x0, x1) in enumerate([(14, 46, 470, 740), (70, 34, 520, 740)]):
        n = 9
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append((x0 + (x1 - x0) * t, y0 + sag * 4 * t * (1 - t)))
        flags = []
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            mx, my = (ax + bx) / 2, (ay + by) / 2
            c = cols[(i + gi * 2) % len(cols)]
            flags.append(f'<path d="M{f(ax + 3)} {f(ay + 1)} L{f(bx - 3)} {f(by + 1)} L{f(mx)} {f(my + 24)}Z" fill="{c}"/>'
                         f'<path d="M{f(ax + 3)} {f(ay + 1)} L{f(mx)} {f(my + 24)} L{f(mx - 2)} {f(my + 20)}Z" fill="#000" opacity="0.08"/>')
        line = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)
        p.append(f'<g><animateTransform attributeName="transform" type="rotate" values="-0.8 {x1} {y0};0.8 {x1} {y0};-0.8 {x1} {y0}" dur="{5 + gi}s" repeatCount="indefinite"/>'
                 f'<path d="{line}" stroke="{"#8a7060" if not dark else "#b9a8c8"}" stroke-width="1.4" fill="none"/>{"".join(flags)}</g>')
    # fairy lights (dark) along the lower garland
    if dark:
        r = random.Random(143)
        p.append("".join(f'<circle cx="{f(500 + i * 24)}" cy="{f(150 + 16 * math.sin(i / 2))}" r="3" fill="{cols[i % 6]}">{twinkle(r.uniform(1, 2), r.uniform(0, 2), .2)}</circle>'
                         f'<circle cx="{f(500 + i * 24)}" cy="{f(150 + 16 * math.sin(i / 2))}" r="9" fill="{cols[i % 6]}" opacity="0.15"/>' for i in range(10)))
    # balloons
    def balloon(x, y, c, s, dl):
        return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;2 -6;0 0" dur="{f(4 + s)}s" begin="-{dl}s" repeatCount="indefinite"/>'
                f'<path d="M{x} {f(y + 34 * s)} q-6 30 4 60 q8 30 -2 70" stroke="{"#9a8a80" if not dark else "#a89bb8"}" stroke-width="1" fill="none"/>'
                f'<path d="M{x} {f(y - 32 * s)} C{f(x + 30 * s)} {f(y - 32 * s)} {f(x + 28 * s)} {f(y + 18 * s)} {x} {f(y + 32 * s)} C{f(x - 28 * s)} {f(y + 18 * s)} {f(x - 30 * s)} {f(y - 32 * s)} {x} {f(y - 32 * s)}Z" fill="{c}"/>'
                f'<path d="M{f(x - 4 * s)} {f(y + 36 * s)} h{f(8 * s)} l{f(-4 * s)} {f(-6 * s)}z" fill="{c}"/>'
                f'<ellipse cx="{f(x - 10 * s)}" cy="{f(y - 14 * s)}" rx="{f(5 * s)}" ry="{f(10 * s)}" transform="rotate(25 {f(x - 10 * s)} {f(y - 14 * s)})" fill="#fff" opacity="0.45"/>'
                f'<path d="M{f(x + 8 * s)} {f(y - 26 * s)} C{f(x + 24 * s)} {f(y - 20 * s)} {f(x + 24 * s)} {f(y + 10 * s)} {f(x + 6 * s)} {f(y + 26 * s)}" stroke="#000" stroke-opacity="0.12" stroke-width="{f(6 * s)}" fill="none"/></g>')
    for (x, y, ci, s, dl) in [(560, 200, 0, 1.0, 0), (612, 170, 2, 1.1, 1), (664, 210, 1, .95, 2), (590, 250, 4, .85, 1.5), (640, 260, 3, .9, .5), (690, 150, 5, .8, 2.5)]:
        p.append(balloon(x, y, cols[ci], s, dl))
    # cake
    cx, cy = 520, 404
    cream = "#fff6ec" if not dark else "#e8dccf"
    p.append(f'<ellipse cx="{cx}" cy="{cy + 2}" rx="62" ry="8" fill="#000" opacity="0.12"/>'
             f'<ellipse cx="{cx}" cy="{cy - 2}" rx="58" ry="7" fill="{"#d9d4cf" if not dark else "#8a8090"}"/>'
             f'<rect x="{cx - 44}" y="{cy - 40}" width="88" height="36" rx="4" fill="#f4a3b8"/>'
             f'<rect x="{cx - 44}" y="{cy - 26}" width="88" height="6" fill="{cream}"/>'
             f'<path d="M{cx - 44} {cy - 40} h88 v6 q-6 8 -11 0 q-6 8 -11 0 q-6 8 -11 0 q-6 8 -11 0 q-6 8 -11 0 q-6 8 -11 0 q-6 8 -11 0 q-6 8 -11 0z" fill="{cream}"/>'
             f'<rect x="{cx - 30}" y="{cy - 66}" width="60" height="26" rx="4" fill="#8fd3c8"/>'
             f'<path d="M{cx - 30} {cy - 66} h60 v5 q-5 7 -10 0 q-5 7 -10 0 q-5 7 -10 0 q-5 7 -10 0 q-5 7 -10 0 q-5 7 -10 0z" fill="{cream}"/>'
             + "".join(f'<circle cx="{cx - 36 + i * 12}" cy="{cy - 14}" r="2" fill="{cols[i % 6]}"/>' for i in range(7)))
    for i, dx in enumerate([-16, 0, 16]):
        x = cx + dx
        p.append(f'<rect x="{x - 2}" y="{cy - 84}" width="4" height="18" rx="1" fill="{cols[i + 1]}"/>'
                 f'<path d="M{x - 2} {cy - 80} l4 -2 M{x - 2} {cy - 74} l4 -2" stroke="#fff" stroke-width="1"/>'
                 f'<circle cx="{x}" cy="{cy - 92}" r="9" fill="#ffd25a" opacity="0.2">{twinkle(.8, i * .3, .5)}</circle>'
                 f'<path d="M{x} {cy - 98} q4 5 0 9 q-4 -4 0 -9z" fill="#ffb02e"><animateTransform attributeName="transform" type="skewX" values="0;6;-4;0" dur="0.9s" begin="-{i * .3}s" repeatCount="indefinite"/></path>'
                 f'<path d="M{x} {cy - 95} q2 3 0 5 q-2 -2 0 -5z" fill="#fff3b0"/>')
    # presents
    def gift(x, y, w, h, c, rib):
        return (f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{c}"/>'
                f'<rect x="{x - 3}" y="{y - h - 8}" width="{w + 6}" height="10" fill="{c}"/><rect x="{x - 3}" y="{y - h - 8}" width="{w + 6}" height="10" fill="#000" opacity="0.1"/>'
                f'<rect x="{x + w / 2 - 4}" y="{y - h - 8}" width="8" height="{h + 8}" fill="{rib}"/>'
                f'<path d="M{x + w / 2} {y - h - 8} c-14 -14 -22 -2 -10 2z M{x + w / 2} {y - h - 8} c14 -14 22 -2 10 2z" fill="{rib}"/>'
                f'<rect x="{x + w / 2 + 4}" y="{y - h}" width="{w / 2 - 4}" height="{h}" fill="#000" opacity="0.08"/>')
    p.append(gift(612, 410, 44, 34, cols[2], cols[1]) + gift(664, 412, 34, 26, cols[4], cols[0]) + gift(430, 412, 30, 22, cols[3], cols[5]))
    # confetti + streamers
    r = random.Random(147)
    shape = lambda c: f'<rect x="-2.5" y="-4" width="5" height="8" rx="1" fill="{c}"/>'
    p.append("".join(falling(shape(r.choice(cols)), r.uniform(400, 740), r.uniform(-60, 20), r.uniform(7, 11), r.uniform(0, 11)) for _ in range(20)))
    for i in range(5):
        x = r.uniform(80, 400); y = r.uniform(420, 470)
        p.append(f'<path d="M{f(x)} {f(y)} q8 -10 16 0 t16 0 t16 0" stroke="{cols[i]}" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
    return svg("".join(p), "".join(defs))


SCENES = {"printemps": lambda d: spring(d), "ete": summer, "automne": autumn, "hiver": winter,
          "paques": lambda d: spring(d, easter=True), "nouvelan": newyear, "anniversaire": birthday}
